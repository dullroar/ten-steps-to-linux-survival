#!/usr/bin/env python3
"""Host-side replay of the admin lab machine rows. Run me when: replay-host.sh calls it.

The reader enters the machine with `docker.sh machine shell admin` on a real terminal and types
`sudo reboot`, later `sudo shutdown -h now`. This script does exactly that on a pseudo-terminal,
and observes what the reader would observe:

  C-Step10-055  sudo reboot: the session ends, the machine comes back by itself (the launcher
                restarts a container that ended with SIGHUP), a marker in /run and /tmp is gone,
                PID 1 started later, a marker in the machine's persistent layer survives, the
                machine's services were stopped by init on the way down and started again, and
                the reader can log in again.
  C-Step10-056  sudo shutdown -h now: the session ends, init stops the running service
                (cron and labsvc), the container is observed exited (status 130: SIGINT, the
                kernel's end of PID 1 after reboot(RB_POWER_OFF)) and stays down until started.
"""
import os
import pty
import re
import select
import signal
import subprocess
import sys
import time

DOCKER_SH = os.environ["LAB_DOCKER_SH"]
GROUP = os.environ.get("LAB_GROUP", "admin")
MACHINE = os.environ.get("LAB_MACHINE", "box")
REPORT = os.environ["LAB_HOST_REPORT"]
INSTANCE = os.environ.get("LAB_MACHINE_INSTANCE", "")
PROMPT = re.compile(r"learner@lab:[^\r\n]*\$ $")
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b[()][A-Z0-9]|\x1b[=>]|\r")
SCENARIO = "admin/machine"


def log(msg):
    print("replay-host: " + msg, file=sys.stderr, flush=True)


def d(*args, timeout=120):
    """docker.sh ARGS... -> (status, stdout)"""
    p = subprocess.run([DOCKER_SH, *args], capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout


def machine_exec(script, root=False):
    """One command inside the machine (a script for bash -c). Returns (status, stdout)."""
    args = ["machine", "exec"] + (["--root"] if root else []) + [GROUP, MACHINE, "--", "bash", "-c", script]
    return d(*args)


class Shell:
    """`docker.sh machine shell admin` on a pseudo-terminal: the reader's own way in."""

    def __init__(self):
        self.buf = ""
        pid, fd = pty.fork()
        if pid == 0:
            env = dict(os.environ, TERM="xterm-256color", LAB_MACHINE_INSTANCE=INSTANCE)
            os.execvpe("bash", ["bash", DOCKER_SH, "machine", "shell", GROUP, MACHINE], env)
        self.pid, self.fd = pid, fd
        import fcntl, struct, termios
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 120, 0, 0))
        self.eof = False

    def read(self, timeout):
        """Read what is available (up to timeout seconds). Returns False at end of file."""
        r, _, _ = select.select([self.fd], [], [], timeout)
        if not r:
            return True
        try:
            data = os.read(self.fd, 65536)
        except OSError:
            data = b""
        if not data:
            self.eof = True
            return False
        self.buf += ANSI.sub("", data.decode("utf-8", "replace"))
        return True

    def wait_for(self, regex, timeout):
        end = time.time() + timeout
        pat = re.compile(regex, re.M)
        while time.time() < end:
            if pat.search(self.buf):
                return True
            if not self.read(0.2):
                return bool(pat.search(self.buf))
        return bool(pat.search(self.buf))

    def wait_prompt(self, timeout=60):
        end = time.time() + timeout
        while time.time() < end:
            if PROMPT.search(self.buf.rstrip("\n") if False else self.buf):
                return True
            if not self.read(0.2):
                return False
        return False

    def type(self, text):
        self.buf = ""
        try:
            os.write(self.fd, (text + "\n").encode())
        except OSError:
            self.eof = True

    def run(self, text, timeout=30):
        """Type a command at the prompt, wait for the prompt, return what it printed."""
        self.type(text)
        self.wait_prompt(timeout)
        out = self.buf
        lines = out.split("\n")
        return "\n".join(lines[1:-1]).strip()

    def wait_end(self, timeout):
        """Wait until the session ends (the machine took it down). Returns the status or None."""
        end = time.time() + timeout
        while time.time() < end:
            if not self.read(0.3):
                break
            if self.eof:
                break
        try:
            while time.time() < end:
                pid, status = os.waitpid(self.pid, os.WNOHANG)
                if pid:
                    return os.waitstatus_to_exitcode(status)
                time.sleep(0.2)
        except ChildProcessError:
            return 0
        return None

    def close(self):
        try:
            os.kill(self.pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            os.waitpid(self.pid, 0)
        except OSError:
            pass
        try:
            os.close(self.fd)
        except OSError:
            pass


class Row:
    def __init__(self, rid, command, seq):
        self.rid, self.command, self.seq = rid, command, seq
        self.n = 0
        self.fails = []
        self.observed = "n/a"
        self.detail = []

    def check(self, cond, message):
        self.n += 1
        if not cond:
            self.fails.append(message)
        return bool(cond)

    def write(self):
        status = "fail" if self.fails or self.n == 0 else "pass"
        fields = [self.rid, status, str(self.n), "n/a", str(self.observed), self.command, "", SCENARIO,
                  str(self.seq), "; ".join(self.fails) if self.fails else "; ".join(self.detail)]
        with open(REPORT, "a") as f:
            f.write("\t".join(x.replace("\t", " ").replace("\n", " ") for x in fields) + "\n")
        log("%s %s %s" % (status.upper(), self.rid, "; ".join(self.fails)))


def machine_state():
    return d("machine", "state", GROUP, MACHINE)[1].strip()


def machine_status():
    return d("machine", "status", GROUP, MACHINE)[1].strip()


def container_name():
    rc, out = d("machine", "state", GROUP, MACHINE)   # make sure the launcher knows the machine
    p = subprocess.run(["docker", "ps", "-a", "--filter", "label=io.tensteps.lab.run", "--format",
                        '{{.Names}}\t{{.Label "io.tensteps.lab.run"}}'], capture_output=True, text=True)
    for line in p.stdout.splitlines():
        name, run = line.split("\t")
        if name.endswith("-m-%s-%s" % (GROUP, MACHINE)) and run.startswith(INSTANCE + "-"):
            return name
    return None


def press_command(sh, command, row):
    """Type COMMAND at the prompt. The command does not return: finit's reboot and shutdown wait
    until init ends the session, so its own status is never seen (the catalog says n/a)."""
    sh.type(command)
    row.observed = "n/a"
    row.check(True, "the command %r was typed at the reader's prompt" % command)


def services_restarted(init_old, init_new, services):
    """True when every service (old_start, new_start) is a new process: it started after the old
    init did and after the new init did. Start times are field 22 of /proc/PID/stat (ticks since
    the host booted), so they cannot coincide the way PIDs can in a fresh PID namespace."""
    try:
        io, inw = int(init_old), int(init_new)
        pairs = [(int(a), int(b)) for a, b in services]
    except ValueError:
        return False
    return inw > io and all(old > 0 and new > 0 and new > old and new >= inw for old, new in pairs)


def reboot_row():
    row = Row("C-Step10-055", "sudo reboot", 1)
    # --- state before
    rc, out = machine_exec(
        "set -e; echo before > /run/boot-marker; echo before > /tmp/boot-marker; echo persistent > ~/boot-test; "
        "echo \"$(awk '{print $22}' /proc/1/stat) $(cat /proc/1/comm) $(pgrep -x cron | head -1) $(pgrep -f /usr/local/sbin/labsvc | head -1) $(awk '{print $22}' /proc/$(pgrep -x cron | head -1)/stat) $(awk '{print $22}' /proc/$(pgrep -f /usr/local/sbin/labsvc | head -1)/stat)\"")
    row.check(rc == 0, "state before the reboot could be recorded (status %s): %s" % (rc, out.strip()))
    try:
        start0, comm, cron0, labsvc0, cron_st0, lab_st0 = out.split()[:6]
    except ValueError:
        start0, comm, cron0, labsvc0, cron_st0, lab_st0 = "0", "?", "0", "0", "0", "0"
    row.check(comm == "finit", "PID 1 is finit, a real init (it is %r)" % comm)
    row.check(machine_state() == "running" and d("machine", "boots", GROUP, MACHINE)[1].strip() == "1", "boot 1, running")
    # --- the printed command, on a real terminal
    sh = Shell()
    try:
        row.check(sh.wait_prompt(60), "the reader gets a prompt in the machine")
        sh.type("whoami")
        sh.wait_prompt(15)
        row.check(re.search(r"^learner$", sh.buf, re.M) is not None, "the reader is the ordinary account learner")
        press_command(sh, "sudo reboot", row)
        end = sh.wait_end(60)
        row.check(end is not None, "the session ended within 60 seconds")
        row.check("status" not in sh.buf, "the shell did not get to run another command")
    finally:
        sh.close()
    # --- the machine comes back by itself
    ok = d("machine", "wait", GROUP, MACHINE, "boots", "2", "60")[0] == 0
    row.check(ok, "the machine booted a second time without a manual start")
    row.check(d("machine", "wait", GROUP, MACHINE, "ready", "60")[0] == 0, "the machine is ready again")
    rc, out = machine_exec(
        "echo \"$(awk '{print $22}' /proc/1/stat) $(cat /proc/1/comm) $(pgrep -x cron | head -1) $(pgrep -f /usr/local/sbin/labsvc | head -1) $(awk '{print $22}' /proc/$(pgrep -x cron | head -1)/stat) $(awk '{print $22}' /proc/$(pgrep -f /usr/local/sbin/labsvc | head -1)/stat)\"; "
        "test ! -e /run/boot-marker && echo runtime-gone; test ! -e /tmp/boot-marker && echo tmp-gone; "
        "cat ~/boot-test; cat /var/log/labsvc.log")
    lines = out.split("\n")
    try:
        start1, comm1, cron1, labsvc1, cron_st1, lab_st1 = lines[0].split()[:6]
    except ValueError:
        start1, comm1, cron1, labsvc1, cron_st1, lab_st1 = "0", "?", "0", "0", "0", "0"
    row.check(int(start1) > int(start0), "PID 1 started later (start time %s > %s)" % (start1, start0))
    row.check("runtime-gone" in lines and "tmp-gone" in lines, "the markers in /run and /tmp are gone")
    row.check("persistent" in lines, "the marker in the machine's persistent storage survived")
    # PIDs may coincide (a new PID namespace, the same start order); start times cannot.
    row.check(services_restarted(start0, start1, [(cron_st0, cron_st1), (lab_st0, lab_st1)]),
              "init started cron and labsvc again after the reboot (start ticks: init %s -> %s, cron %s -> %s, labsvc %s -> %s)"
              % (start0, start1, cron_st0, cron_st1, lab_st0, lab_st1))
    row.check(any("SIGTERM received, flushing" in l for l in lines) and any("stopped cleanly" in l for l in lines),
              "init stopped the service labsvc on the way down (its log says so)")
    row.check(sum(1 for l in lines if " started pid " in l) >= 2, "labsvc started once per boot")
    st = machine_status()
    row.detail.append("status after: " + st)
    row.check(st.startswith("state running boots 2"), "state is %r" % st)
    # --- the reader can log in again
    sh = Shell()
    try:
        row.check(sh.wait_prompt(60), "a new login gets a prompt")
        sh.type("id -un; ls /etc/finit.d | head -3; cat ~/boot-test")
        sh.wait_prompt(15)
        row.check("learner" in sh.buf and "lab.conf" in sh.buf and "persistent" in sh.buf, "the new session works: id, ls, the old file")
    finally:
        sh.close()
    row.write()


def halt_row():
    row = Row("C-Step10-056", "sudo shutdown -h now", 2)
    row.check(machine_state() == "running", "the machine runs before the halt")
    rc, out = machine_exec("echo \"$(pgrep -x cron) $(pgrep -f /usr/local/sbin/labsvc | head -1)\"")
    try:
        cron, labsvc = out.split()[:2]
    except ValueError:
        cron, labsvc = "0", "0"
    row.check(cron.isdigit() and cron != "0", "cron runs (pid %s) before the halt" % cron)
    name = container_name()
    row.check(name is not None, "the machine container was found")
    sh = Shell()
    try:
        row.check(sh.wait_prompt(60), "the reader gets a prompt in the machine")
        press_command(sh, "sudo shutdown -h now", row)
        end = sh.wait_end(60)
        row.check(end is not None, "the session ended within 60 seconds")
    finally:
        sh.close()
    row.check(d("machine", "wait", GROUP, MACHINE, "state", "exited", "60")[0] == 0, "the machine container exited")
    st = machine_status()
    row.check(st == "state exited boots 2 exit-code 130", "status is %r" % st)
    # stays down
    time.sleep(15)
    st2 = machine_status()
    row.check(st2 == st, "still exited after 15 seconds, no restart (%r)" % st2)
    rc, _ = d("machine", "shell", GROUP, MACHINE)
    row.check(rc != 0, "a login is refused while the machine is down")
    # init stopped the services: the machine's console log and the service's own persistent log
    logs = subprocess.run(["docker", "logs", name], capture_output=True, text=True).stdout + \
        subprocess.run(["docker", "logs", name], capture_output=True, text=True).stderr if name else ""
    logs = ANSI.sub("", logs)
    row.check(re.search(r"Stopping cron daemon\s*\[\s*OK", logs) is not None, "the console log says init stopped cron (it ran as pid %s)" % cron)
    row.check(re.search(r"Stopping lab service", logs) is not None, "the console log says init stopped labsvc (it ran as pid %s)" % labsvc)
    row.check("Powering down" in logs, "init powered the machine down")
    import io, tarfile
    raw = subprocess.run(["docker", "cp", "%s:/var/log/labsvc.log" % name, "-"], capture_output=True).stdout if name else b""
    try:
        svc = tarfile.open(fileobj=io.BytesIO(raw)).extractfile("labsvc.log").read().decode()
    except Exception:
        svc = ""
    last = svc.strip().split("\n")[-2:]
    row.check(len(last) == 2 and "SIGTERM received" in last[0] and "stopped cleanly" in last[1],
              "the service log ends with its clean stop: %r" % last)
    # it runs again only when started
    rc = subprocess.run(["docker", "start", name], capture_output=True).returncode if name else 1
    row.check(rc == 0, "docker start brings it back")
    row.check(d("machine", "wait", GROUP, MACHINE, "ready", "60")[0] == 0 and machine_state() == "running",
              "the machine runs again after the start, and not before")
    row.write()


def main():
    reboot_row()
    halt_row()
    return 0


if __name__ == "__main__":
    sys.exit(main())
