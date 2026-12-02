#!/usr/bin/env python3
"""Runner of the operations lab replay. Run me when: replay.sh calls it (as root, in the lab container).

Usage: runner.py REPORT [SCENARIO ...]

For each scenario of scenarios.py it resets the practice root (the workspace.sh reset that
`lab reset` runs), applies the lessons (labs/operations/prepare.sh, the same script the reader
runs as `lab prepare operations LESSON`) and opens ONE persistent session, so the working
directory, files, background jobs and `$!` carry from row to row as at the reader's prompt:

  pipe   a Bash as the learner (strict: no capabilities, no_new_privs, clean environment,
         LANG=en_US.UTF-8) with stdout, stderr and status captured apart;
  tty    the reader's interactive `bash -i` (its ~/.bashrc, TERM xterm-256color) on a real
         pseudo-terminal (pexpect). Output is the merged terminal text. Used where the book's
         result depends on a terminal (`ps` lists the shell's own TTY, `&` prints a job line,
         `[1]+ Terminated` notices);
  root   a one-shot Bash as root of the root exercise environment (the book's `#` prompt);
  term   tmux with the reader's login shell for full-screen programs (top, man, info):
         keys are sent, the screen is read back.

A row whose catalog locator is a command line (`#cmd`, `#fence`) runs the command text read from
the chapter in /book at that line, so the book itself is what runs. For a Try it, Check, Variation
or prose row the table gives the command, and the runner asserts that the text is printed in the
chapter (rows that name an adaptation say so). Every row writes one report line with the number of
assertions that were evaluated.
"""
import os
import re
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

BOOK = os.environ.get("LAB_BOOK", "/book")
PRACTICE = os.environ.get("LAB_PRACTICE", "/home/learner/practice")
LIB = BOOK + "/exercises/linux/env/lib.sh"
CATALOG = BOOK + "/exercises/linux/coverage/catalog/operations.tsv"
LAB_PREPARE = HERE + "/prepare.sh"
BOUND = {"exercise", "error", "script", "keys", "variation", "check"}
ROW_TIMEOUT = 60
TERM_NAME = "xterm-256color"
SCREEN_PROMPT = r"^learner@\S+:\S*\$$"   # the prompt line on a tmux screen (trailing space stripped)

HEADER = "row\tstatus\tassertions\texpected_status\tobserved_status\tcommand\tdiagnostic\tscenario\tseq\tdetail"
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b[()][0-9A-B]|\x1b[=>]")


def load_catalog():
    rows = []
    with open(CATALOG, encoding="utf-8") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            cells = line.rstrip("\n").split("\t")
            rows.append(dict(zip(head, cells)))
    return rows


CATALOG_ROWS = load_catalog()
BY_ID = {r["id"]: r for r in CATALOG_ROWS}
INDEX = {r["id"]: i for i, r in enumerate(CATALOG_ROWS)}
_chapters = {}


def chapter_lines(name):
    if name not in _chapters:
        with open(os.path.join(BOOK, name), encoding="utf-8") as fh:
            _chapters[name] = fh.read().split("\n")
    return _chapters[name]


def chapter_text(name):
    return re.sub(r"\s+", " ", "\n".join(chapter_lines(name)))


PROMPT_RE = re.compile(r"^(~ )?[$%#] ")


def strip_prompt(line):
    return PROMPT_RE.sub("", line, count=1)


def printed_command(row):
    """The command text of a `#cmd` or one-line `#fence` row, read from the chapter at its locator."""
    m = re.match(r"^(.+\.md):(\d+)(?:-(\d+))?#(cmd|fence)$", row["cur_loc"])
    if not m:
        return None
    s = int(m.group(2))
    e = int(m.group(3) or s)
    lines = chapter_lines(m.group(1))[s - 1:e]
    if m.group(4) == "fence":
        inner = [l for l in lines[1:-1] if l.strip()]
        return strip_prompt(inner[0]) if len(inner) == 1 else None
    lines[0] = strip_prompt(lines[0])
    return "\n".join(lines)


def in_book(cmd, rowid):
    """True when every command of the text appears in the chapter of the row (spaces collapsed)."""
    name = BY_ID[rowid]["cur_loc"].split(":")[0]
    text = chapter_text(name)
    for part in re.split(r"\s*;\s*", cmd):
        part = re.sub(r"\s+", " ", part.strip())
        if part and part not in text:
            return False
    return True


# ------------------------------------------------------------------ the learner sessions

def learner_env():
    return dict(os.environ, LAB_PRACTICE=PRACTICE, LAB_BOOK=BOOK)


class PipeSession:
    """One persistent Bash as the learner. Every command runs inside a brace group, so `cd` and
    variables persist; stdout, stderr and the status go to files."""

    def __init__(self):
        self.cap = tempfile.mkdtemp(prefix="lab-operations-")
        os.chmod(self.cap, 0o777)
        self.n = 0
        self.proc = subprocess.Popen(
            ["bash", "-c", ". %s; lab_learner bash --noprofile --norc" % LIB],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            cwd="/", env=learner_env(),
        )
        self.noise = ""
        self._exec("cd %s" % PRACTICE, capture=False)

    def _send(self, text):
        self.proc.stdin.write(text.encode())
        self.proc.stdin.flush()

    def _wait(self, token):
        buf = b""
        end = time.time() + ROW_TIMEOUT
        fd = self.proc.stdout.fileno()
        while token.encode() not in buf:
            left = end - time.time()
            if left <= 0:
                raise TimeoutError("session did not answer within %ss" % ROW_TIMEOUT)
            r, _, _ = select.select([fd], [], [], min(left, 1.0))
            if r:
                chunk = os.read(fd, 65536)
                if not chunk:
                    raise EOFError("session ended")
                buf += chunk
        return buf.decode(errors="replace").replace(token + "\n", "")

    def _exec(self, cmd, capture=True, wrap=False):
        self.n += 1
        token = "__LAB_DONE_%d__" % self.n
        o, e, r, p = (os.path.join(self.cap, x) for x in ("out", "err", "rc", "pwd"))
        body = "( %s\n)" % cmd if wrap else "{ %s\n}" % cmd
        script = (
            "%s >%s 2>%s </dev/null\n"
            "echo $? >%s; pwd >%s\n"
            "echo %s\n" % (body, o, e, r, p, token)
        )
        self._send(script)
        self.noise += self._wait(token)
        if not capture:
            return None
        rd = lambda path: open(path, "rb").read().decode("utf-8", "replace")
        return int(rd(r).strip()), rd(o), rd(e), rd(p).strip()

    def run(self, cmd):
        """Run a command in the session itself. Returns (status, stdout, stderr, cwd_after)."""
        return self._exec(cmd)

    def probe(self, cmd):
        """Run a check command in a subshell (it cannot move the session). (status, out, err)."""
        rc, out, err, _ = self._exec(cmd, wrap=True)
        return rc, out, err

    def quiet(self, cmd):
        return self._exec(cmd)[0]

    def close(self):
        try:
            self._send("exit\n")
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()
        shutil.rmtree(self.cap, ignore_errors=True)


class TtyShell:
    """The reader's interactive Bash on a real pseudo-terminal (pexpect). After the startup files
    ran, PROMPT_COMMAND prints `<<STATUS>>` before every prompt, so the status of a command is
    read at the moment the reader would see the next prompt. Output is the terminal text of the
    command (the echo of the typed line removed, escape sequences removed). stderr and stdout are
    merged, as on the reader's screen."""

    def __init__(self):
        import pexpect
        self.pexpect = pexpect
        env = dict(learner_env(), TERM=TERM_NAME)
        self.child = pexpect.spawn(
            "bash", ["-c", ". %s; cd %s; lab_learner bash -i" % (LIB, PRACTICE)],
            env=env, encoding="utf-8", timeout=30, dimensions=(50, 200), cwd="/")
        self.child.expect(r"learner@\S+:\S*\$ ")
        self.child.sendline("PROMPT_COMMAND='printf \"<<%s>>\\n\" $?'")
        self.child.expect(r"<<\d+>>\r?\n")
        self.child.expect(r"learner@\S+:\S*\$ ")
        self.last_text = ""

    def run(self, cmd, timeout=30):
        """Type one line, wait for the next prompt. Returns (status, text, None, None)."""
        self.child.sendline(cmd)
        self.child.expect(r"<<(\d+)>>\r?\n", timeout=timeout)
        rc = int(self.child.match.group(1))
        raw = self.child.before
        self.child.expect(r"learner@\S+:\S*\$ ", timeout=timeout)
        # bash prints a pending job notice ([1]+ Terminated ...) after the marker and before the prompt
        raw = raw + self.child.before
        text = ANSI.sub("", raw).replace("\r\n", "\n").replace("\r", "")
        if cmd != "":
            text = text.split("\n", 1)[1] if "\n" in text else ""
        else:
            text = text.lstrip("\n")
        self.last_text = text
        return rc, text, "", ""

    def probe(self, cmd):
        rc, text, _, _ = self.run(cmd)
        return rc, text, ""

    def quiet(self, cmd):
        return self.run(cmd)[0]

    def close(self):
        try:
            self.child.sendline("exit")
            self.child.expect(self.pexpect.EOF, timeout=10)
        except Exception:
            pass
        self.child.close(force=True)


class RootShell:
    """One-shot commands as root of the root exercise environment (the book's # prompt)."""

    def __init__(self):
        self.noise = ""

    def run(self, cmd):
        r = subprocess.run(["bash", "--noprofile", "--norc", "-c", cmd], cwd="/root", env=dict(
            os.environ, HOME="/root", USER="root", LOGNAME="root", LANG="en_US.UTF-8", TERM=TERM_NAME),
            capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
        return r.returncode, r.stdout, r.stderr, "/root"

    def probe(self, cmd):
        rc, out, err, _ = self.run(cmd)
        return rc, out, err

    def quiet(self, cmd):
        return self.run(cmd)[0]

    def close(self):
        pass


class Term:
    """tmux on a real pseudo-terminal running the reader's login shell as the learner, for the
    full-screen programs. Keys go in with send-keys; the screen comes back with capture-pane."""

    def __init__(self, width=80, height=24):
        self.tmp = tempfile.mkdtemp(prefix="lab-operations-tmux-")
        os.chmod(self.tmp, 0o755)
        self.conf = os.path.join(self.tmp, "tmux.conf")
        with open(self.conf, "w") as f:
            f.write('set -g default-terminal "%s"\nset -g escape-time 0\nset -g status off\n'
                    'set -g history-limit 3000\n' % TERM_NAME)
        os.chmod(self.conf, 0o644)
        self.sock = "labops%d" % os.getpid()
        rc, out, err = self._tm("new-session", "-d", "-x", str(width), "-y", str(height), "-s", "s",
                                "-c", PRACTICE, "bash -l")
        if rc != 0:
            raise RuntimeError("tmux did not start: " + err)
        self.wait(SCREEN_PROMPT, 15)

    def _tm(self, *args):
        r = subprocess.run(
            ["bash", "-c", '. %s; lab_learner "$@"' % LIB, "x", "tmux", "-L", self.sock, "-f", self.conf] + list(args),
            cwd="/", env=dict(learner_env(), TERM=TERM_NAME), capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout, r.stderr

    def screen(self):
        rc, out, err = self._tm("capture-pane", "-p", "-t", "s")
        return [l.rstrip() for l in out.split("\n")]

    def text(self):
        lines = self.screen()
        while lines and not lines[-1]:
            lines.pop()
        return "\n".join(lines)

    def type(self, text, enter=True):
        self._tm("send-keys", "-t", "s", "-l", text)
        if enter:
            self._tm("send-keys", "-t", "s", "Enter")

    def key(self, *names):
        self._tm("send-keys", "-t", "s", *names)

    def wait(self, regex, timeout=8.0):
        end = time.time() + timeout
        pat = re.compile(regex, re.M)
        while True:
            t = self.text()
            if pat.search(t):
                return t
            if time.time() > end:
                raise AssertionError("screen never showed %r; it shows:\n%s" % (regex, t))
            time.sleep(0.1)

    def clear(self):
        self.key("C-l")
        time.sleep(0.3)

    def status(self):
        """Type `echo status:$?` and read the status of the command that just ended."""
        self.type('echo "status:$?"')
        t = self.wait(r"^status:\d+$")
        return int(re.findall(r"^status:(\d+)$", t, re.M)[-1])

    def close(self):
        self._tm("kill-server")
        shutil.rmtree(self.tmp, ignore_errors=True)


def as_learner(args, **kw):
    return subprocess.run(
        ["bash", "-c", '. %s; lab_learner "$@"' % LIB, "x"] + args,
        cwd="/", env=learner_env(), capture_output=True, text=True, timeout=120, **kw)


def reset_practice():
    r = as_learner(["bash", BOOK + "/exercises/linux/workspace.sh", "reset"])
    if r.returncode != 0:
        raise RuntimeError("workspace reset failed: " + r.stderr)


def lesson(name):
    r = as_learner(["bash", "-c", 'cd "$LAB_PRACTICE" && bash "$0" "$1"', LAB_PREPARE, name])
    if r.returncode != 0:
        raise RuntimeError("prepare.sh %s failed: %s" % (name, r.stderr))
    return r.stdout


def pids(name, exact=True):
    """PIDs of processes by name (runs as root, sees every process of the container)."""
    r = subprocess.run(["pgrep", "-x" if exact else "-f", name], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split()]


def alive(pid):
    try:
        with open("/proc/%d/stat" % pid) as f:
            return f.read().rsplit(")", 1)[1].split()[0] != "Z"
    except (OSError, IndexError):
        return False


def wait_until(fn, timeout=5.0, step=0.1):
    end = time.time() + timeout
    while time.time() < end:
        if fn():
            return True
        time.sleep(step)
    return bool(fn())


def clean_children():
    """Kill what a scenario may leave behind (the learner's disposable processes only)."""
    for pat in ("vi-decoy", "sleep", "memhog-marker"):
        subprocess.run(["pkill", "-9", "-u", "learner", "-x" if pat != "memhog-marker" else "-f", pat],
                       capture_output=True)


# ------------------------------------------------------------------ rows and assertions

class Row:
    def __init__(self, id, kind="pipe", **kw):
        self.id = id
        self.kind = kind
        self.kw = kw


def R(id, **kw):
    """A row run in the pipe session (stdout, stderr and status apart)."""
    return Row(id, "pipe", **kw)


def T(id, **kw):
    """A row run in the interactive Bash on a pseudo-terminal (merged terminal text)."""
    return Row(id, "tty", **kw)


def S(id, **kw):
    """A row run as root (the book's # prompt)."""
    return Row(id, "root", **kw)


def K(id, fn, **kw):
    """A full-screen row in tmux. fn(term, res) drives the keys and returns the observed status."""
    return Row(id, "term", fn=fn, **kw)


class Result:
    def __init__(self):
        self.n = 0
        self.fails = []

    def check(self, ok, what):
        self.n += 1
        if not ok:
            self.fails.append(what)

    def eq(self, got, want, what):
        self.check(got == want, "%s: got %r, want %r" % (what, got, want))


NOTICE = re.compile(r"^\[\d+\][+-]?\s+(Terminated|Done|Killed|Stopped|Running|Exit \d+|Interrupt)\b.*$", re.M)


NOTICE_LINE = re.compile(NOTICE.pattern + r"\n?", re.M)


def split_notices(text):
    """(text without the job notices bash prints before a prompt, [notice lines])."""
    found = [m.group(0) for m in NOTICE.finditer(text)]
    return NOTICE_LINE.sub("", text), found


def lines_of(text):
    return text.split("\n")[:-1] if text.endswith("\n") else text.split("\n") if text else []


class Run:
    """What a row ran: every step's status, stdout and stderr, and the session."""

    def __init__(self, session, steps, rc_of=-1, notices=None):
        self.session = session
        self.steps = steps            # [(cmd, rc, out, err)]
        self.rc_of = rc_of            # the step that is the row's own command (default: the last)
        self.notices = notices or [[] for _ in steps]   # job notices ([1]+ Terminated ...) printed with each step

    @property
    def rc(self):
        return self.steps[self.rc_of][1]

    @property
    def out(self):
        return self.steps[self.rc_of][2]

    @property
    def err(self):
        return self.steps[self.rc_of][3]

    def outs(self):
        return [s[2] for s in self.steps]

    def rcs(self):
        return [s[1] for s in self.steps]


def evaluate(row, cat, run, cwd_after, res, merged):
    kw = row.kw
    rc, out, err = run.rc, run.out, run.err
    want_rc = kw.get("st")
    if want_rc is None:
        s = cat["expected_status"]
        want_rc = int(s) if s.isdigit() else (None if s == "nonzero" else 0)
    if cat["expected_status"] == "nonzero" and want_rc is None:
        res.check(rc != 0, "exit status is nonzero (got %s)" % rc)
    elif cat["expected_status"] != "n/a" or "st" in kw:
        res.eq(rc, want_rc, "exit status")
    if "out" in kw:
        res.eq(out, kw["out"], "stdout")
    if "set" in kw:
        res.eq(sorted(lines_of(out)), sorted(kw["set"]), "stdout lines (any order)")
    if "has" in kw:
        for s in kw["has"]:
            res.check(s in out, "output lacks %r (got %r)" % (s, out[:300]))
    if "hasnot" in kw:
        for s in kw["hasnot"]:
            res.check(s not in out, "output holds %r" % s)
    if "re" in kw:
        res.check(re.fullmatch(kw["re"], out, re.S) is not None, "output %r does not match %r" % (out[:300], kw["re"]))
    if "nlines" in kw:
        res.eq(len(lines_of(out)), kw["nlines"], "number of output lines")
    if not merged:
        if "err" in kw:
            res.eq(err, kw["err"], "stderr")
        elif "errre" in kw:
            res.check(re.fullmatch(kw["errre"], err, re.S) is not None, "stderr %r does not match %r" % (err, kw["errre"]))
        else:
            res.eq(err, "", "stderr is empty")
    for desc, ok in (kw["fn"](run) if "fn" in kw else []):
        res.check(ok, desc)
    for cmd, want in kw.get("probes", []):
        prc, pout, perr = run.session.probe(cmd)
        res.check(prc == 0 and pout == want,
                  "probe %r: status %s, got %r (stderr %r), want %r" % (cmd, prc, pout, perr, want))
    if "pwd" in kw:
        res.eq(cwd_after, PRACTICE if kw["pwd"] == "." else PRACTICE + "/" + kw["pwd"], "working directory afterwards")


def write_report(path, cells):
    cells = [str(c).replace("\t", " ").replace("\n", " ") for c in cells]
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("\t".join(cells) + "\n")


def run_row(row, scen, seq, session, report_file):
    kw = row.kw
    cat = BY_ID[row.id]
    res = Result()
    merged = row.kind == "tty"
    steps = kw.get("steps")
    cmd = kw.get("cmd")
    if steps is None:
        if cmd is None:
            cmd = printed_command(cat) or cat["action"]
        steps = [cmd]
    # a step is a command, or (command, hook): hook(session, rc, out) runs after it, for example
    # a bounded wait until the killed process is gone
    steps = [(st, None) if isinstance(st, str) else st for st in steps]
    shown = " ; ".join(st for st, _ in steps)
    run = None
    cw = ""
    try:
        if "lesson" in kw:
            lesson(kw["lesson"])
        if kw.get("pre"):
            for p in ([kw["pre"]] if isinstance(kw["pre"], str) or callable(kw["pre"]) else kw["pre"]):
                if callable(p):
                    p(session)
                elif session.quiet(p) != 0:
                    res.check(False, "setup step %r failed" % p)
        if "cwd" in kw:
            want = PRACTICE if kw["cwd"] == "." else os.path.join(PRACTICE, kw["cwd"])
            session.quiet("cd %s" % want)
            _, pw, _, _ = session.run("pwd")
            res.eq(pw.strip().split("\n")[-1], want, "starting directory")
        if kw.get("book", True):
            for st, _ in steps:
                if st not in kw.get("unprinted", ()):
                    res.check(in_book(st, row.id), "the chapter does not print %r" % st)
        done = []
        notes = []
        for st, hook in steps:
            rc, out, err, cw = session.run(st)
            if merged:
                out, found = split_notices(out)
            else:
                found = []
            done.append((st, rc, out, err))
            notes.append(found)
            if hook:
                hook(session, rc, out)
        run = Run(session, done, kw.get("rc_of", -1), notes)
        evaluate(row, cat, run, cw, res, merged)
        if kw.get("post"):
            for p in ([kw["post"]] if isinstance(kw["post"], str) or callable(kw["post"]) else kw["post"]):
                p(session) if callable(p) else session.quiet(p)
    except Exception as exc:  # a broken session fails the row, never passes it
        res.check(False, "exception: %r" % (exc,))
    ok = not res.fails and res.n > 0
    rc = run.rc if run else -1
    out = run.out if run else ""
    err = run.err if run else ""
    diag = ""
    if cat["kind"] == "error" or kw.get("diag"):
        src = out if merged else err
        first = next((l for l in src.split("\n") if l.strip()), "")
        diag = first or kw.get("diag", "")
    detail = "; ".join(res.fails)[:900]
    if not ok:
        detail += " | stdout=%r stderr=%r" % (out[:400], err[:300])
    obs = "n/a" if cat["expected_status"] == "n/a" else str(rc)
    write_report(report_file, [cat["id"], "pass" if ok else "fail", res.n, cat["expected_status"], obs,
                               shown, diag, "operations/" + scen, seq, detail])
    if not ok:
        sys.stderr.write("FAIL %s: %s\n" % (row.id, detail))
    return ok


def run_term_row(row, scen, seq, term_factory, report_file):
    """A full-screen row: a fresh terminal for the row, so a stuck program cannot leak into the next."""
    cat = BY_ID[row.id]
    res = Result()
    rc = "-1"
    shown = row.kw.get("cmd", cat["action"])
    term = None
    try:
        if "lesson" in row.kw:
            lesson(row.kw["lesson"])
        term = term_factory()
        rc = row.kw["fn"](term, res)
    except Exception as exc:
        res.check(False, "exception: %r" % (exc,))
        if term is not None:
            try:
                res.fails.append("screen: " + term.text()[-400:])
            except Exception:
                pass
    finally:
        if term is not None:
            term.close()
    ok = not res.fails and res.n > 0
    obs = str(rc) if cat["expected_status"] != "n/a" else "n/a"
    write_report(report_file, [cat["id"], "pass" if ok else "fail", res.n, cat["expected_status"], obs,
                               shown, "", "operations/" + scen, seq, "; ".join(res.fails)[:900]])
    if not ok:
        sys.stderr.write("FAIL %s: %s\n" % (row.id, "; ".join(res.fails)))
    return ok


def main():
    report = sys.argv[1]
    only = set(sys.argv[2:])
    with open(report, "w", encoding="utf-8") as fh:
        fh.write(HEADER + "\n")
    import scenarios
    seen = set()
    fails = 0
    total = 0
    for sc in scenarios.SCENARIOS:
        if only and sc["name"] not in only:
            continue
        reset_practice()
        clean_children()
        for name in sc.get("lessons", []):
            lesson(name)
        kind = sc.get("session", "pipe")
        session = None
        last = -1
        try:
            if kind == "pipe":
                session = PipeSession()
            elif kind == "tty":
                session = TtyShell()
            elif kind == "root":
                session = RootShell()
            for seq, row in enumerate(sc["rows"], 1):
                if row.id in seen:
                    raise RuntimeError("row %s is in two scenarios" % row.id)
                seen.add(row.id)
                if INDEX[row.id] < last:
                    raise RuntimeError("scenario %s: %s is out of catalog order" % (sc["name"], row.id))
                last = INDEX[row.id]
                if row.kind == "term":
                    ok = run_term_row(row, sc["name"], seq, lambda: Term(*sc.get("size", (80, 24))), report)
                else:
                    ok = run_row(row, sc["name"], seq, session, report)
                total += 1
                fails += 0 if ok else 1
            for cmd in sc.get("cleanup", []):
                session.quiet(cmd)
        finally:
            if session is not None:
                session.close()
            clean_children()
    bound = {r["id"] for r in CATALOG_ROWS if r["kind"] in BOUND}
    missing = sorted(bound - seen)
    sys.stderr.write("replay operations: %d rows run, %d failed, %d bound rows without a scenario%s\n" % (
        total, fails, len(missing), (": " + " ".join(missing)) if missing and not only else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
