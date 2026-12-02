#!/usr/bin/env python3
"""Reader path of a lab machine, exactly as the README prints it.

Run me when: docker.sh selftest runs it, or you change how `docker.sh machine` starts, restarts or removes a machine.

Usage: reader_machine_test.py DOCKER_SH GROUP [NAME]

What it does, in this order (every wait is bounded):

  1. `machine up GROUP` from a shell that then exits. When that shell is gone, its whole
     process group gets SIGHUP and then SIGKILL, as a closing terminal or a job runner does.
  2. `machine shell GROUP` on a real pseudo-terminal. It types a marker command, then `sudo reboot`.
     The session must end by itself, and the machine must boot a second time without help.
  3. `machine shell GROUP` again: the marker in /tmp is gone (tmpfs), the marker in the
     persistent layer is still there, and PID 1 started later.
  4. `sudo shutdown -h now` in that session: the session ends, the machine stays down
     (exited, status 130, still two boots) for a quiet period.
  5. `machine down GROUP`: the container, its state directory and its restart supervisor are gone.

Prints one ok or FAIL line per step. Exit status 0 only if all steps pass. Standard library only.
"""
import os
import pty
import re
import select
import signal
import subprocess
import sys
import time
import fcntl
import struct
import termios

DOCKER_SH, GROUP = sys.argv[1], sys.argv[2]
MACHINE = sys.argv[3] if len(sys.argv) > 3 else ""
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b[()][A-Z0-9]|\x1b[=>]|\r")
PROMPT = re.compile(r"[$#] $")
FAILED = []


def step(ok, text):
    print(("ok   " if ok else "FAIL ") + text, flush=True)
    if not ok:
        FAILED.append(text)
    return ok


def docker_sh(*args, timeout=180):
    p = subprocess.run(["bash", DOCKER_SH, *args], capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout + p.stderr).strip()


def target():
    return [GROUP] + ([MACHINE] if MACHINE else [])


def status():
    rc, out = docker_sh("machine", "status", *target())
    m = re.match(r"state (\S+) boots (\d+) exit-code\s*(\S*)", out)
    return (m.group(1), int(m.group(2)), m.group(3)) if m else ("?", 0, "?")


def wait_for(cond, limit, every=0.5):
    end = time.time() + limit
    while time.time() < end:
        if cond():
            return True
        time.sleep(every)
    return cond()


class Shell:
    """`docker.sh machine shell GROUP` on a pseudo-terminal, the reader's way in."""

    def __init__(self):
        self.buf = ""
        pid, fd = pty.fork()
        if pid == 0:
            os.execvpe("bash", ["bash", DOCKER_SH, "machine", "shell", *target()], dict(os.environ, TERM="xterm-256color"))
        self.pid, self.fd, self.eof = pid, fd, False
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 200, 0, 0))

    def read(self, timeout):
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

    def wait_prompt(self, limit=90):
        end = time.time() + limit
        while time.time() < end:
            if PROMPT.search(self.buf):
                return True
            if not self.read(0.3):
                return False
        return False

    def run(self, text, limit=60):
        """Type a command at the prompt; return what it printed."""
        self.buf = ""
        os.write(self.fd, (text + "\n").encode())
        self.read(0.3)
        end = time.time() + limit
        while time.time() < end:
            body = "\n".join(self.buf.split("\n")[1:])
            if PROMPT.search(body.rstrip("\n").split("\n")[-1] + " ") and body.strip():
                break
            if not self.read(0.3):
                break
        return "\n".join(self.buf.split("\n")[1:-1]).strip()

    def end_session(self, limit):
        """Wait for the launcher to end (the machine took the session down). Return its exit status or None."""
        end = time.time() + limit
        while time.time() < end:
            try:
                p, st = os.waitpid(self.pid, os.WNOHANG)
            except ChildProcessError:
                return -1
            if p:
                return os.waitstatus_to_exitcode(st)
            self.read(0.3)
        return None

    def kill(self):
        try:
            os.kill(self.pid, signal.SIGKILL)
            os.waitpid(self.pid, 0)
        except (ProcessLookupError, ChildProcessError):
            pass


def supervisor_alive():
    rc, out = docker_sh("machine", "supervisor", *target())
    return rc == 0 and out.strip().isdigit(), out.strip()


def main():
    # 1. machine up from a shell that exits; then the shell's process group is killed.
    p = subprocess.Popen(["bash", "-c", 'bash "$0" machine up "$@"', DOCKER_SH, *target()], stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
    try:
        out, _ = p.communicate(timeout=240)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        step(False, "machine up did not return in 240 s")
        return 1
    step(p.returncode == 0 and "is up" in out, "machine up returns 0 and says the machine is up")
    for sig in (signal.SIGHUP, signal.SIGKILL):
        try:
            os.killpg(p.pid, sig)
        except ProcessLookupError:
            pass
        time.sleep(0.5)
    st = status()
    step(st[0] == "running" and st[1] == 1, "after the launching shell and its process group are gone: running, boot 1 (%s)" % (st,))
    alive, pid = supervisor_alive()
    step(alive, "the restart supervisor outlives the launching shell (pid %s)" % pid)

    # 2. enter on a real PTY; type the printed commands.
    sh = Shell()
    ok = sh.wait_prompt(90)
    step(ok, "machine shell reaches a prompt on a real terminal" + ("" if ok else " (saw %r)" % sh.buf[-300:]))
    if not ok:
        sh.kill()
        return finish()
    who = sh.run("id -un")
    step(who.splitlines()[-1:] == ["learner"] if who else False, "the session runs as learner (%r)" % who[-40:])
    sh.run("touch /var/tmp/survives-reboot; touch /tmp/gone-after-reboot; ls /var/tmp/survives-reboot /tmp/gone-after-reboot | wc -l")
    pid1 = sh.run("stat -c %Y /proc/1")
    os.write(sh.fd, b"sudo reboot\n")
    rc = sh.end_session(90)
    step(rc is not None, "sudo reboot ends the session by itself (launcher exit status %s)" % rc)
    sh.kill()
    step(wait_for(lambda: status()[1] >= 2 and status()[0] == "running", 90), "the machine comes back by itself: running, boot 2 (%s)" % (status(),))
    step(wait_for(lambda: docker_sh("machine", "exec", *target(), "--", "true")[0] == 0, 60), "the booted machine accepts a command again")

    # 3. enter again.
    sh = Shell()
    step(sh.wait_prompt(90), "machine shell again after the reboot")
    out = sh.run("ls /var/tmp/survives-reboot /tmp/gone-after-reboot 2>&1")
    step("/var/tmp/survives-reboot" in out and "cannot access '/tmp/gone-after-reboot'" in out and "cannot access '/var/tmp" not in out,
         "persistent file survived, /tmp file is gone (%r)" % out[-90:])
    up = sh.run("stat -c %Y /proc/1")
    a, b = (pid1.splitlines() or [""])[-1], (up.splitlines() or [""])[-1]
    step(a.isdigit() and b.isdigit() and int(b) > int(a), "PID 1 started later than before the reboot (%s, then %s)" % (a, b))

    # 4. halt.
    os.write(sh.fd, b"sudo shutdown -h now\n")
    rc = sh.end_session(90)
    step(rc is not None, "sudo shutdown -h now ends the session (launcher exit status %s)" % rc)
    sh.kill()
    step(wait_for(lambda: status()[0] == "exited", 90), "the machine stops: %s" % (status(),))
    time.sleep(20)
    st = status()
    step(st[0] == "exited" and st[1] == 2 and st[2] == "130", "20 s later it is still down, exit status 130, still 2 boots (%s)" % (st,))
    rc, out = docker_sh("machine", "shell", *target(), timeout=30)
    step(rc != 0 and "not running" in out, "machine shell refuses a stopped machine and says how to start it")

    return finish()


def finish():
    # 5. machine down cleans up.
    alive, pid = supervisor_alive()
    rc, out = docker_sh("machine", "down", *target())
    step(rc == 0, "machine down succeeds")
    step(status()[0] == "missing", "the container is gone after machine down")
    if alive:
        step(wait_for(lambda: not os.path.exists("/proc/%s" % pid), 10), "the restart supervisor is gone after machine down")
    print("reader machine test: %s" % ("PASS" if not FAILED else "FAIL (%d)" % len(FAILED)))
    return 1 if FAILED else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    finally:
        pass
