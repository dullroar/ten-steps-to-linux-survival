#!/usr/bin/env python3
"""Replay of the start group: runs the printed commands of Step-1.md, Step00.md, Step01.md and
Colophon.md and writes the report.

Run me when: replay.sh calls me inside the lab container (as root).

Usage: replay.py REPORT

scenarios.txt is the table: ordered scenarios, each with ordered rows (catalog IDs). A row
runs the command that the book prints (taken from the line numbers of the catalog row, so
the text cannot drift from the chapter) or an explicit `cmd`, as the learner, in a real
shell. Then it asserts what the reader would see, and the exit status of that command.
The expected status comes from the catalog. See README.md for the table format.

Sessions
  pipe  one persistent non-interactive bash per scenario (the book's shell state carries
        over: cd, variables, open file descriptors, background jobs). Standard output and
        standard error of each row go to separate files.
  tty   one persistent interactive `bash -l` in a real pseudo-terminal (tmux, TERM=xterm),
        for ping with Ctrl-C, lynx, telnet and ssh. The screen text is what is asserted.
Users: learner (no capabilities, no_new_privs, like the reader's shell), priv (learner in
the root exercise environment, sudo works), root.
Python standard library only.
"""
import csv
import os
import re
import select
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time

BOOK = os.environ.get("LAB_BOOK", "/book")
LABS_DIR = os.environ.get("LAB_LABS_DIR", "exercises/linux/labs")
HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG = os.path.join(BOOK, "exercises/linux/coverage/catalog/start.tsv")
GROUP = "start"
PRACTICE = os.environ.get("LAB_PRACTICE", "/home/learner/practice")
LAB_PATH = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
TMP = "/tmp/lab-start-replay"
DEFAULT_TIMEOUT = 30

COLUMNS = "row\tstatus\tassertions\texpected_status\tobserved_status\tcommand\tdiagnostic\tscenario\tseq\tdetail"
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07|\x1b[()][A-Z0-9]|\r")


def log(msg):
    print("replay: " + msg, file=sys.stderr, flush=True)


# --------------------------------------------------------------------------- catalog and book

def load_catalog():
    with open(CATALOG, encoding="utf-8", newline="") as fh:
        return {r["id"]: r for r in csv.DictReader(fh, delimiter="\t")}


# a command that would run a script: a shell as a command word or after a pipe, ./x, source, .
EXEC_WORDS = re.compile(r"(^|[;&|\n]\s*)(sudo\s+)?(ba|da)?sh(\s|$)|\|\s*(sudo\s+)?(ba|da)?sh\b|(^|[;&|\n]\s*)\./\S|(^|[;&|\n]\s*)(source|\.)\s")
PROMPT = re.compile(r"^~?\s?[$#%]\s+")


def book_command(row):
    """The command the book prints at the catalog locator (prompt removed)."""
    m = re.match(r"(.+?):(\d+)(?:-(\d+))?#(\w+)$", row["cur_loc"])
    if not m:
        raise ValueError("bad locator " + row["cur_loc"])
    lines = open(os.path.join(BOOK, m.group(1)), encoding="utf-8").read().split("\n")
    start, tag = int(m.group(2)), m.group(4)
    if tag == "fence":
        i = start  # 0-based index of the first line inside the fence
        while not lines[i].strip():
            i += 1
        first = lines[i]
        out = [PROMPT.sub("", first, count=1)]
        j = i
        while first.rstrip().endswith("\\"):  # a continuation line
            j += 1
            first = lines[j]
            out.append(first)
        return "\n".join(out)
    if tag != "cmd":
        raise ValueError("%s: tag %s has no book command; give a cmd line" % (row["id"], tag))
    end = int(m.group(3) or start)
    out = lines[start - 1:end]
    out[0] = PROMPT.sub("", out[0], count=1)
    # a heredoc runs on to its terminator line
    hm = re.search(r"<<-?\s*'?\"?(\w+)'?\"?", out[0])
    if hm:
        k = end
        while k < len(lines) and lines[k].strip() != hm.group(1):
            out.append(lines[k])
            k += 1
        out.append(lines[k])
    return "\n".join(out)


# --------------------------------------------------------------------------- scenario table

class Row:
    def __init__(self, rid, opts):
        self.id, self.opts, self.steps = rid, opts, []
        self.cmd = None


class Scenario:
    def __init__(self, name, opts):
        self.name, self.opts, self.rows = name, opts, []


def parse_table(path):
    scenarios, cur, row = [], None, None
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0].isspace() and line.split(None, 1)[0] in ("cmd", "setup", "after", "rootsetup", "sh", "shl"):
            kw = line.split(None, 1)[0]
            rawtext = line.strip()[len(kw):].strip()
            if kw == "cmd":
                if rawtext.startswith("@rows"):
                    row.cmd = ("@rows", rawtext.split()[1:])
                else:
                    row.cmd = rawtext.replace("\\N", "\n")
            else:
                row.steps.append((n, [kw, rawtext]))
            continue
        try:
            words = shlex.split(line)
        except ValueError as e:
            raise SystemExit("scenarios.txt:%d: %s" % (n, e))
        if not line[0].isspace():
            kw, rest = words[0], words[1:]
            opts = dict(w.split("=", 1) for w in rest[1:] if "=" in w)
            if kw == "scenario":
                cur = Scenario(rest[0], opts)
                scenarios.append(cur)
            elif kw == "row":
                row = Row(rest[0], opts)
                cur.rows.append(row)
            else:
                raise SystemExit("scenarios.txt:%d: unknown keyword %s" % (n, kw))
        else:
            row.steps.append((n, words))
    return scenarios


# --------------------------------------------------------------------------- users and sessions

def user_prefix(user):
    env = ["env", "-i", "PATH=" + LAB_PATH, "TERM=xterm", "LANG=en_US.UTF-8", "LANGUAGE=en_US:en",
           "LAB_BOOK=" + BOOK, "LAB_PRACTICE=" + PRACTICE, "LAB_GROUP=" + GROUP, "LAB_LABS_DIR=" + LABS_DIR]
    if user == "root":
        return env + ["HOME=/root", "USER=root", "LOGNAME=root", "SHELL=/bin/bash"]
    pre = ["setpriv", "--reuid=learner", "--regid=learner", "--init-groups"]
    if user == "learner":  # the reader's session: empty capability sets and no_new_privs
        pre += ["--bounding-set=-all", "--inh-caps=-all", "--no-new-privs"]
    return pre + ["--"] + env + ["HOME=/home/learner", "USER=learner", "LOGNAME=learner", "SHELL=/bin/bash"]


def expand_cwd(cwd):
    return cwd.replace("~", "/home/learner", 1) if cwd.startswith("~") else cwd


def run_as(user, argv, timeout=60, cwd="/", stdin=None):
    """Run a harness command as USER; returns (rc, stdout, stderr)."""
    r = subprocess.run(user_prefix(user) + list(argv), cwd=cwd if user == "root" else None,
                       capture_output=True, text=True, timeout=timeout, input=stdin, errors="replace")
    return r.returncode, r.stdout, r.stderr


class Pipe:
    """A persistent non-interactive bash. A row's output goes to files."""

    def __init__(self, user, cwd):
        self.user, self.cwd, self.n = user, expand_cwd(cwd), 0
        self.dir = tempfile.mkdtemp(prefix="pipe-", dir=TMP)
        os.chmod(self.dir, 0o1777)
        self.start()

    def start(self):
        prefix = user_prefix(self.user)
        self.p = subprocess.Popen(prefix + ["bash", "--noprofile", "--norc"], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True,
                                  cwd=self.cwd if self.user == "root" else None)
        # the learner drops privileges before the chdir, so cd inside the shell
        self.send("cd %s\n" % shlex.quote(self.cwd))
        self.collect(None, 10)

    def send(self, text):
        self.p.stdin.write(text.encode())
        self.p.stdin.flush()

    def collect(self, n, timeout):
        """Read the marker line of row N. Returns the status, or None on timeout."""
        marker = "@@END %d " % (self.n if n is None else n)
        end, buf = time.time() + timeout, b""
        if n is None:
            self.send("printf '@@END %d %%s@@\\n' \"$?\"\n" % self.n)
        fd = self.p.stdout.fileno()
        while time.time() < end:
            r, _, _ = select.select([fd], [], [], 0.2)
            if r:
                chunk = os.read(fd, 65536)
                if not chunk:
                    return None
                buf += chunk
                m = re.search(rb"@@END %d (\d+)@@" % (self.n if n is None else n), buf)
                if m:
                    return int(m.group(1))
        return None

    def run(self, cmd, timeout):
        self.n += 1
        out, err = os.path.join(self.dir, "%d.out" % self.n), os.path.join(self.dir, "%d.err" % self.n)
        self.send("{\n%s\n} >%s 2>%s </dev/null\nprintf '@@END %d %%s@@\\n' \"$?\"\n" % (cmd, out, err, self.n))
        rc = self.collect(self.n, timeout)
        timed_out = rc is None
        if timed_out:
            self.kill()
            self.start()
        read = lambda f: open(f, errors="replace").read() if os.path.exists(f) else ""
        return rc, read(out), read(err), timed_out

    def quiet(self, cmd, timeout=30):
        """A harness command in the session; no row. Returns (rc, stdout)."""
        self.n += 1
        out = os.path.join(self.dir, "%d.out" % self.n)
        self.send("{\n%s\n} >%s 2>&1 </dev/null\nprintf '@@END %d %%s@@\\n' \"$?\"\n" % (cmd, out, self.n))
        rc = self.collect(self.n, timeout)
        return rc, (open(out, errors="replace").read() if os.path.exists(out) else "")

    def kill(self):
        try:
            os.killpg(self.p.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        try:
            self.p.wait(5)
        except Exception:
            pass

    def close(self):
        # leave no background job behind (servers started by the book's commands)
        self.kill()


class Tty:
    """An interactive login shell in a real PTY, inside tmux (TERM=xterm). The screen is text."""
    PROMPT_RE = re.compile(r"learner@lab:[^\n]*\$ ?$")

    def __init__(self, user, cwd, name):
        self.user, self.cwd, self.name = user, expand_cwd(cwd), name
        self.sock = os.path.join(TMP, "tmux-%s.sock" % name)
        conf = os.path.join(TMP, "tmux.conf")
        with open(conf, "w") as fh:
            fh.write('set -g default-terminal "xterm"\nset -g history-limit 5000\nset -g status off\n')
        os.chmod(conf, 0o644)
        self.conf = conf
        rc, out, err = self.tmux("new-session", "-d", "-s", "lab", "-x", "200", "-y", "50", "-c", self.cwd, "bash -l")
        if rc != 0:
            raise RuntimeError("cannot start tmux: " + err)
        self.wait_prompt(20, lines=1)

    def tmux(self, *args, timeout=20):
        return run_as(self.user, ["tmux", "-f", self.conf, "-S", self.sock] + list(args), timeout=timeout)

    def screen(self):
        rc, out, err = self.tmux("capture-pane", "-p", "-J", "-t", "lab", "-S", "-")
        return ANSI.sub("", out).rstrip("\n")

    def wait_for(self, regex, timeout):
        end, rx = time.time() + timeout, re.compile(regex, re.M)
        text = ""
        while True:
            text = self.screen()
            if rx.search(text):
                return text
            if time.time() >= end:
                return None
            time.sleep(0.2)

    def wait_prompt(self, timeout, lines=2):
        """Wait until the screen ends with the prompt. LINES: how many prompt lines the screen must hold,
        so that the old prompt (before the typed command shows) does not count as 'finished':
        the line with the typed command and the new prompt make two. The screen is cleared before a command."""
        end = time.time() + timeout
        while time.time() < end:
            text = self.screen()
            rows = text.rstrip("\n").split("\n") if text else [""]
            if self.PROMPT_RE.search(rows[-1]) and sum(1 for r in rows if r.startswith("learner@lab:")) >= lines:
                return True
            time.sleep(0.2)
        return False

    def clear(self):
        self.tmux("send-keys", "-t", "lab", "C-l")
        time.sleep(0.3)
        self.tmux("clear-history", "-t", "lab")

    def type(self, text, enter=True):
        if text:
            self.tmux("send-keys", "-t", "lab", "-l", "--", text)
        if enter:
            self.tmux("send-keys", "-t", "lab", "Enter")

    def key(self, name):
        self.tmux("send-keys", "-t", "lab", name)

    def status(self):
        self.type('echo "RC:"$?')
        text = self.wait_for(r"^RC:(\d+)$", 10)
        if text is None:
            return None
        return int(re.search(r"^RC:(\d+)$", text, re.M).group(1))

    def close(self):
        self.tmux("kill-server")


# --------------------------------------------------------------------------- assertions

def unesc(s):
    return s.replace("\\n", "\n").replace("\\t", "\t").replace("\\r", "\r")


class Fail(Exception):
    pass


def check_text(what, text, op, args):
    """Assertions on a block of text. Returns the number of checks made (1) or raises Fail."""
    text = text.replace("\r", "")
    if op == "has":
        ok = unesc(args[0]) in text
    elif op == "lacks":
        ok = unesc(args[0]) not in text
    elif op == "line":
        ok = unesc(args[0]) in [ln.rstrip("\r") for ln in text.split("\n")]
    elif op == "is":
        ok = text.strip("\n") == unesc(args[0]).strip("\n")
    elif op == "empty":
        ok = text.strip() == ""
    elif op == "re":
        ok = re.search(args[0], text, re.M) is not None
    elif op == "nore":
        ok = re.search(args[0], text, re.M) is None
    elif op == "first":
        ok = text.strip("\n").split("\n")[0] == unesc(args[0])
    elif op == "last":
        ok = text.strip("\n").split("\n")[-1] == unesc(args[0])
    elif op == "count":  # count of LINES containing TEXT: == N, or >= N when args[1] starts with >=
        n = sum(1 for ln in text.split("\n") if unesc(args[0]) in ln)
        want = args[1]
        ok = n >= int(want[2:]) if want.startswith(">=") else n == int(want)
    elif op == "order":  # the texts appear in this order, each on a later line than the one before
        pos = 0
        ok = True
        for t in args:
            i = text.find(unesc(t), pos)
            if i < 0:
                ok = False
                break
            pos = i + len(unesc(t))
    else:
        raise SystemExit("unknown text assertion " + op)
    if not ok:
        raise Fail("%s %s %s failed; %s was: %s" % (what, op, " ".join(args), what, text[-600:].replace("\n", " | ")))
    return 1


def check_file(words):
    path = words[0]
    op = words[1]
    args = words[2:]
    if op == "exists":
        ok = os.path.lexists(path)
    elif op == "missing":
        ok = not os.path.lexists(path)
    elif op == "mode":
        ok = os.path.exists(path) and format(os.stat(path).st_mode & 0o777, "03o") == args[0]
    elif op == "same":
        ok = os.path.exists(path) and os.path.exists(args[0]) and open(path, "rb").read() == open(args[0], "rb").read()
    elif op in ("has", "lacks", "line", "is", "re", "nore", "first", "last", "count", "empty", "order"):
        if not os.path.exists(path):
            raise Fail("file %s does not exist" % path)
        return check_text("file " + path, open(path, errors="replace").read(), op, args)
    else:
        raise SystemExit("unknown file assertion " + op)
    if not ok:
        raise Fail("file %s %s %s failed" % (path, op, " ".join(args)))
    return 1


# --------------------------------------------------------------------------- the runner

class Runner:
    def __init__(self, report, catalog):
        self.report, self.catalog = report, catalog
        self.fh = open(report, "a", encoding="utf-8")
        self.fails = 0
        self.pending = None  # a tty command that still runs (waiting for a later row to end it)

    def write(self, rid, status, nassert, expected, observed, command, diag, scenario, seq, detail=""):
        fields = [rid, status, str(nassert), expected, str(observed), command, diag, scenario, str(seq), detail]
        line = "\t".join(f.replace("\t", " ").replace("\n", " ").replace("\r", " ") for f in fields)
        self.fh.write(line + "\n")
        self.fh.flush()
        if status != "pass":
            self.fails += 1
            log("FAIL %s: %s" % (rid, detail))

    def status_ok(self, expected, rc):
        if expected == "n/a":
            return True
        if rc is None:
            return False
        if expected == "nonzero":
            return rc != 0
        return rc == int(expected)

    def lesson(self, names):
        for name in names.split():
            grp, _, lesson = name.rpartition("/")
            grp = grp or GROUP
            rc, out, err = run_as("learner", ["lab", "prepare", grp, lesson], timeout=120)
            if rc != 0:
                raise Fail("lab prepare %s %s failed: %s %s" % (grp, lesson, out, err))

    def run_scenario(self, sc):
        log("scenario " + sc.name)
        user = sc.opts.get("user", "learner")
        cwd = sc.opts.get("cwd", "~/practice")
        if sc.opts.get("prepare"):
            try:
                self.lesson(sc.opts["prepare"])
            except Fail as e:
                for seq, row in enumerate(sc.rows, 1):
                    self.write(row.id, "fail", 0, self.catalog[row.id]["expected_status"], "n/a", "lab prepare", "", sc.name, seq, str(e))
                return
        sessions = {}
        guard_bad = sc.opts.get("guard") == "bad-script"
        try:
            for seq, row in enumerate(sc.rows, 1):
                sname = row.opts.get("session", "pipe")  # pipe | tty | tty:NAME (another terminal)
                kind = "pipe" if sname == "pipe" else "tty"
                ruser = row.opts.get("user", user)
                key = (sname, ruser)
                try:
                    if key not in sessions:
                        sessions[key] = Pipe(ruser, row.opts.get("cwd", cwd)) if kind == "pipe" else Tty(ruser, row.opts.get("cwd", cwd), re.sub(r"\W", "-", sc.name + "-" + sname))
                    self.run_row(sc, seq, row, kind, sessions[key])
                except Fail as e:
                    self.write(row.id, "fail", 0, self.catalog[row.id]["expected_status"], "n/a",
                               (row.cmd or "")[:80], "", sc.name, seq, str(e))
        finally:
            for s in sessions.values():
                s.close()

    # ------------------------------------------------------------------ one row
    def run_row(self, sc, seq, row, kind, sess):
        cat = self.catalog[row.id]
        expected = cat["expected_status"]
        timeout = int(row.opts.get("timeout", DEFAULT_TIMEOUT))
        if row.cmd is None:
            cmd = book_command(cat)
        elif isinstance(row.cmd, tuple):
            cmd = "\n".join(book_command(self.catalog[r]) for r in row.cmd[1])
        else:
            cmd = row.cmd
        # the one safety rule of the lab: the book's bad script is displayed, never executed
        if sc.opts.get("guard") == "bad-script" and EXEC_WORDS.search(cmd):
            bad = "/srv/lab-web/foocorp/installs/install.sh"
            local = os.path.join(PRACTICE, "install.sh")
            for f in (bad, local):
                if os.path.exists(f) and "rm -rf" in open(f, errors="replace").read():
                    raise Fail("refused to execute while %s holds the bad script" % f)
        report_cmd = cmd
        if cmd.startswith("@keys"):  # the report shows the keys as typed: mv D<Tab>
            report_cmd = cmd[5:].lstrip(" ") + "".join("<%s>" % w[1] for _, w in row.steps if w[0] == "key")
        n = 0
        diag = ""
        detail = ""
        # steps that happen before the command
        for lineno, words in row.steps:
            if words[0] == "lesson":
                self.lesson(" ".join(words[1:]))
            elif words[0] == "rootsetup":
                rc, o, e = run_as("root", ["bash", "-c", " ".join(words[1:])])
                if rc != 0:
                    raise Fail("rootsetup failed (%s): %s %s" % (" ".join(words[1:]), o, e))
            elif words[0] == "setup":
                if kind == "pipe":
                    rc, out = sess.quiet(" ".join(words[1:]))
                    if rc != 0:
                        raise Fail("setup failed (%s): %s" % (" ".join(words[1:]), out))
                else:
                    run_as("learner", ["bash", "-c", " ".join(words[1:])], cwd=PRACTICE)
        observed, screen, out, err, elapsed, after = None, "", "", "", 0.0, ""
        if kind == "pipe":
            t0 = time.time()
            rc, out, err, timed_out = sess.run(cmd, timeout)
            elapsed = time.time() - t0
            observed = rc
            if timed_out:
                self.write(row.id, "timeout", n, expected, "n/a", cmd.split("\n")[0], "", sc.name, seq, "row timed out after %ds" % timeout)
                return
            texts = {"out": out, "err": err}
        else:
            sess.clear()
            wait = "prompt"
            if cmd.startswith("@keys"):  # keys typed without Enter (Tab completion); the steps do the rest
                sess.type(cmd[5:].lstrip(" "), enter=False)
                wait = "none"
            else:
                sess.type(cmd)
            texts = {}
            ended = None
            for lineno, words in row.steps:
                w = words[0]
                if w == "expect":
                    t = float(words[2]) if len(words) > 2 else 20
                    if sess.wait_for(words[1], t) is None:
                        raise Fail("expect %r not seen in %.0fs; screen: %s" % (words[1], t, sess.screen()[-500:].replace("\n", " | ")))
                    n += 1
                elif w == "type":
                    sess.type(unesc(" ".join(words[1:])))
                elif w == "keys":
                    sess.type(unesc(" ".join(words[1:])), enter=False)
                elif w == "ctrl":
                    sess.key("C-" + words[1])
                elif w == "key":
                    sess.key(words[1])
                elif w == "sleep":
                    time.sleep(float(words[1]))
                elif w == "wait":
                    if words[1] == "none":
                        wait = "none"
                    elif words[1] == "prompt":
                        if not sess.wait_prompt(timeout):
                            raise Fail("the command did not return to the prompt in %ds; screen: %s" % (timeout, sess.screen()[-500:].replace("\n", " | ")))
                elif w == "ends":
                    ended = words[1]
                elif w == "screen":  # checked now: a full-screen program leaves no trace afterwards
                    n += check_text("screen", sess.screen(), words[1], words[2:])
            if wait == "prompt":
                if not sess.wait_prompt(timeout):
                    raise Fail("the command did not return to the prompt in %ds; screen: %s" % (timeout, sess.screen()[-500:].replace("\n", " | ")))
                screen = sess.screen()
                observed = sess.status()
                screen = re.sub(r'\n.*echo "RC:"\$\?.*$', "", screen, flags=re.S)
                for lineno, words in row.steps:
                    if words[0] == "then":  # a follow-up command in the same terminal, after the status was read
                        sess.clear()
                        sess.type(" ".join(words[1:]))
                        if not sess.wait_prompt(timeout):
                            raise Fail("the follow-up command did not return to the prompt; screen: %s" % sess.screen()[-500:].replace("\n", " | "))
                        after = after + sess.screen() + "\n"
                if ended and self.pending:
                    # the earlier row's command is the one that just ended
                    prow, pseq, psc, pcmd, pexp, pn, pscreen, pdiag = self.pending
                    self.pending = None
                    self.finish_pending(prow, pseq, psc, pcmd, pexp, pn, pscreen, pdiag, observed, screen)
            else:
                screen = sess.screen()
            texts = {"out": screen, "screen": screen, "followup": after}
        if os.environ.get("STARTLAB_DUMP"):
            with open(os.environ["STARTLAB_DUMP"], "a") as dump:
                dump.write("=== %s rc=%s\n$ %s\n--- out\n%s\n--- err\n%s\n" % (row.id, observed, cmd, texts.get("out", ""), texts.get("err", "")))
        # assertions after the command
        try:
            for lineno, words in row.steps:
                w = words[0]
                if w in ("lesson", "setup", "after", "rootsetup", "expect", "type", "keys", "ctrl", "key", "sleep", "wait", "ends", "then"):
                    continue
                if w == "screen" and kind == "tty":
                    continue
                if w in ("out", "err", "screen", "followup"):
                    if w not in texts:
                        raise Fail("line %d: %s is not available in this session" % (lineno, w))
                    n += check_text(w, texts[w], words[1], words[2:])
                elif w == "file":
                    n += check_file(words[1:])
                elif w == "sh" or w == "shl":
                    rc, o, e = run_as("root" if w == "sh" else "learner", ["bash", "-c", " ".join(words[1:])], cwd="/" if w == "sh" else PRACTICE, timeout=60)
                    if rc != 0:
                        raise Fail("line %d: %s `%s` exited %d: %s %s" % (lineno, w, " ".join(words[1:]), rc, o[-300:], e[-300:]))
                    n += 1
                elif w == "cwd":  # cwd is PATH   (pipe session)
                    rc, o = sess.quiet("pwd")
                    if o.strip() != expand_cwd(words[2]):
                        raise Fail("line %d: cwd is %s, wanted %s" % (lineno, o.strip(), words[2]))
                    n += 1
                elif w == "var":  # var NAME re REGEX | var NAME alive | var NAME dead
                    rc, o = sess.quiet('printf %%s "$%s"' % words[1])
                    if words[2] == "re":
                        n += check_text("$" + words[1], o, "re", words[3:])
                    else:
                        rc2, _ = sess.quiet('kill -0 "$%s"' % words[1])
                        if (words[2] == "alive") != (rc2 == 0):
                            raise Fail("line %d: $%s (%s) is not %s" % (lineno, words[1], o, words[2]))
                        n += 1
                elif w == "elapsed":  # elapsed >= SECONDS   (the row's command took at least this long)
                    if elapsed < float(words[2]):
                        raise Fail("line %d: the command took %.2fs, wanted >= %s" % (lineno, elapsed, words[2]))
                    n += 1
                elif w == "diag":
                    src = texts.get("err", texts.get("screen", ""))
                    check_text("diagnostic source", src, "has", [words[1]])
                    diag = words[1]
                    n += 1
                elif w == "detail":
                    detail = " ".join(words[1:])
                else:
                    raise SystemExit("scenarios.txt:%d: unknown step %s" % (lineno, w))
            for lineno, words in row.steps:
                if words[0] == "after" and kind == "pipe":
                    sess.quiet(" ".join(words[1:]))
            if kind == "tty" and wait != "prompt" and expected != "n/a":
                # the command is still running: its status is known when a later row ends it
                self.pending = (row, seq, sc, cmd, expected, n, screen, diag)
                return
            if not self.status_ok(expected, observed):
                raise Fail("exit status %s, expected %s; stdout: %s stderr: %s" % (observed, expected, texts.get("out", "")[-300:].replace("\n", " | "), texts.get("err", "")[-300:].replace("\n", " | ")))
            if n == 0:
                raise Fail("no assertion made")
            self.write(row.id, "pass", n + 1, expected, "n/a" if observed is None else observed, " ; ".join(report_cmd.split("\n"))[:300], diag, sc.name, seq, detail)
        except Fail as e:
            self.write(row.id, "fail", n, expected, "n/a" if observed is None else observed, " ; ".join(report_cmd.split("\n"))[:300], diag, sc.name, seq, str(e))

    def finish_pending(self, prow, pseq, psc, pcmd, pexp, pn, pscreen, pdiag, observed, screen):
        if self.status_ok(pexp, observed):
            self.write(prow.id, "pass", pn + 1, pexp, observed, pcmd.split("\n")[0], pdiag, psc.name, pseq, "status of the command, seen when it ended")
        else:
            self.write(prow.id, "fail", pn, pexp, observed, pcmd.split("\n")[0], pdiag, psc.name, pseq, "exit status %s" % observed)


def main():
    report = sys.argv[1]
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP, mode=0o1777)
    os.chmod(TMP, 0o1777)
    catalog = load_catalog()
    scenarios = parse_table(os.path.join(HERE, "scenarios.txt"))
    seen = set()
    for sc in scenarios:
        for row in sc.rows:
            if row.id not in catalog:
                raise SystemExit("scenarios.txt: %s is not in the catalog" % row.id)
            if row.id in seen:
                raise SystemExit("scenarios.txt: %s appears twice" % row.id)
            seen.add(row.id)
    runner = Runner(report, catalog)
    only = os.environ.get("STARTLAB_ONLY")  # debugging: comma separated scenario names
    for sc in scenarios:
        if only and sc.name not in only.split(","):
            continue
        runner.run_scenario(sc)
    if runner.pending:
        prow, pseq, psc, pcmd, pexp, pn, pscreen, pdiag = runner.pending
        runner.write(prow.id, "fail", pn, pexp, "n/a", pcmd.split("\n")[0], pdiag, psc.name, pseq, "the command never ended")
    shutil.rmtree(TMP, ignore_errors=True)
    log("%d rows failed" % runner.fails)


if __name__ == "__main__":
    main()
