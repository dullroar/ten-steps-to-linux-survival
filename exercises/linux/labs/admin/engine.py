"""Replay engine of the admin lab (copied from the files lab design). Run me when: you write or read a scenario.

Python 3 standard library only. run.py imports this module and every file in
scenarios/. A scenario is an ordered table of rows. Each row names one catalog
ID and holds the exact command (or keys) the reader types, the user, and the
assertions on what the reader would see. The engine runs the rows in one
persistent Bash session per user, so `cd`, `$?` and background jobs carry from
row to row exactly as they do at the reader's prompt.

Row kinds:
    R(id, command, ...)   a command line run in the session (Bash, no terminal).
    K(id, command, fn)    an interactive action on a real pseudo-terminal
                          (tmux): `fn(k)` types keys and reads the screen.

Keywords of R (an assertion is counted for every check that is evaluated):
    as_user   "learner" (default; no capabilities, no_new_privs: the reader's own shell),
              "priv" (the learner in the root exercise environment: sudo works) or "root"
    pre       shell lines run first, not counted (state the printed block starts from)
    pre_sh    shell lines run first and asserted to succeed (counted)
    rc        override of the expected status (default: the catalog value)
    out       exact stdout lines, [] means empty
    out_set   the same lines in any order
    out_re    regexes that must match stdout; out_not: text that must not appear
    err       exact stderr lines, [] means empty; err_re: regexes for stderr
    sh        shell lines run after the command; each must exit 0 (counted)
    py        callables f(r) that return True (counted); r.out, r.err, r.rc, r.sh()
    diag_class  text for the report when an error row prints nothing (false)
    diag      error rows: regex that must match stderr (or ("out", regex) for stdout);
              the matched line is the diagnostic written to the report
"""
import importlib.util
import os
import re
import select
import shutil
import signal
import subprocess
import tempfile
import time

LEARNER_HOME = "/home/learner"
PATH = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
BOOK = "/book"
MARK = "@@lab-end@@"
TERM = "xterm-256color"
PROMPT = r"^learner@\S+:\S*\$$"   # a shell prompt line on the screen


def _env(user):
    home = "/root" if user == "root" else LEARNER_HOME
    user = "root" if user == "root" else "learner"
    return ["env", "-i", "HOME=" + home, "USER=" + user, "LOGNAME=" + user,
            "SHELL=/bin/bash", "LANG=en_US.UTF-8", "LANGUAGE=en_US:en",
            "PATH=" + PATH, "TERM=" + TERM, "LAB_BOOK=" + BOOK, "LAB_GROUP=admin",
            "LAB_PRACTICE=" + home + "/practice"]


def argv_as(user, *cmd):
    """The command line that runs CMD as USER (the same limits as lib.sh)."""
    if user == "learner":
        pre = ["setpriv", "--reuid=learner", "--regid=learner", "--init-groups",
               "--bounding-set=-all", "--inh-caps=-all", "--no-new-privs", "--"]
    elif user == "priv":
        pre = ["setpriv", "--reuid=learner", "--regid=learner", "--init-groups", "--"]
    else:
        pre = []
    return pre + _env(user) + list(cmd)


def run_as(user, *cmd, timeout=120):
    p = subprocess.run(argv_as(user, *cmd), stdin=subprocess.DEVNULL, capture_output=True,
                       text=True, errors="replace", timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def home_of(user):
    return "/root" if user == "root" else LEARNER_HOME


def real_user(user):
    return "root" if user == "root" else "learner"


# ------------------------------------------------------------------ session

class Session:
    """One persistent Bash for one user. Commands run in `{ ...; }` groups of this shell."""

    def __init__(self, user, cwd):
        self.user = user
        self.tmp = tempfile.mkdtemp(prefix="lab-admin-")
        self.uid = 0 if user == "root" else int(subprocess.check_output(["id", "-u", "learner"]))
        os.chown(self.tmp, self.uid, -1)
        os.chmod(self.tmp, 0o700)
        self.out = os.path.join(self.tmp, "out")
        self.err = os.path.join(self.tmp, "err")
        self.proc = subprocess.Popen(argv_as(user, "bash", "--noprofile", "--norc"),
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, start_new_session=True)
        self._buf = b""
        r = self.exec('cd "%s"' % cwd, track=False)
        if r.rc != 0:
            raise RuntimeError("cannot start %s session in %s: %s" % (user, cwd, r.err.strip()))
        self._send("__rc=0\n")

    def _send(self, text):
        self.proc.stdin.write(text.encode())
        self.proc.stdin.flush()

    def _read_marker(self, timeout):
        end = time.time() + timeout
        while True:
            m = re.search(rb"\n?" + MARK.encode() + rb" (\d+)\n", self._buf)
            if m:
                self._buf = self._buf[m.end():]
                return int(m.group(1))
            left = end - time.time()
            if left <= 0:
                raise TimeoutError("no reply from the %s session within %ds" % (self.user, timeout))
            ready, _, _ = select.select([self.proc.stdout], [], [], min(left, 0.5))
            if ready:
                chunk = os.read(self.proc.stdout.fileno(), 65536)
                if not chunk:
                    raise RuntimeError("the %s session ended" % self.user)
                self._buf += chunk
            elif self.proc.poll() is not None:
                raise RuntimeError("the %s session ended" % self.user)

    def exec(self, command, track=True, timeout=60):
        """Run COMMAND as the reader types it. track: keep its status for the next `$?`."""
        for p in (self.out, self.err):
            open(p, "w").close()
            os.chown(p, self.uid, -1)
        script = '(exit $__rc); { %s\n} </dev/null >"%s" 2>"%s"; __st=$?; %s__pwd=$PWD\nprintf \'\\n%s %%d\\n\' "$__st"\n' % (
            command, self.out, self.err, "__rc=$__st; " if track else "", MARK)
        self._send(script)
        rc = self._read_marker(timeout)
        res = Result()
        res.rc = rc
        res.out = open(self.out, errors="replace").read()
        res.err = open(self.err, errors="replace").read()
        res.session = self
        res.command = command
        return res

    def sh(self, command, timeout=60):
        """A check: run COMMAND without touching `$?`. Returns the status."""
        r = self.exec(command, track=False, timeout=timeout)
        return r.rc

    def pwd(self):
        return self.exec("pwd", track=False).out.strip()

    def close(self):
        try:
            self._send("kill $(jobs -p) 2>/dev/null; exit\n")
        except Exception:
            pass
        try:
            os.killpg(self.proc.pid, signal.SIGKILL)
        except Exception:
            pass
        try:
            self.proc.wait(timeout=5)
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)


class Result:
    rc = 0
    out = ""
    err = ""
    session = None
    command = ""

    def sh(self, command):
        return self.session.sh(command)

    @property
    def lines(self):
        if self.out == "":
            return []
        return self.out.split("\n")[:-1] if self.out.endswith("\n") else self.out.split("\n")


# ---------------------------------------------------------------- terminal

class Terminal:
    """A real pseudo-terminal: tmux runs the reader's login shell as the learner."""

    def __init__(self, cwd, width=80, height=10, tmp=None, mode="learner", env=()):
        self.tmp = tempfile.mkdtemp(prefix="lab-admin-tmux-")
        os.chmod(self.tmp, 0o755)
        conf = os.path.join(self.tmp, "tmux.conf")
        with open(conf, "w") as f:
            f.write('set -g default-terminal "%s"\nset -g escape-time 0\nset -g status off\n'
                    'set -g history-limit 3000\n' % TERM)
        os.chmod(conf, 0o644)
        self.sock = "labadmin%d" % os.getpid()
        self.mode = mode
        self.side = None          # a Session of the same user, for the checks of a T row
        self.catalog = {}
        self.conf = conf
        self.checks = 0
        self.failed = []
        rc, out, err = self._tm("new-session", "-d", "-x", str(width), "-y", str(height), "-s", "s",
                                "-c", cwd, "bash -l")
        if rc != 0:
            raise RuntimeError("tmux did not start: " + err)
        self.wait(PROMPT, 15)

    def _tm(self, *args):
        return run_as(self.mode, "tmux", "-L", self.sock, "-f", self.conf, *args)

    # screen and keys
    def screen(self):
        rc, out, err = self._tm("capture-pane", "-p", "-t", "s")
        return [l.rstrip() for l in out.split("\n")]

    def history(self):
        """Everything the terminal printed, scrollback included."""
        rc, out, err = self._tm("capture-pane", "-p", "-S", "-", "-t", "s")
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

    def clear(self):
        self.key("C-l")
        time.sleep(0.2)

    def reset_screen(self):
        """Clear the screen and the scrollback, so that what follows is only the next command."""
        self.key("C-l")
        time.sleep(0.3)
        self._tm("clear-history", "-t", "s")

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

    def status(self):
        """Type `echo status:$?` and read the status of the command that just ended."""
        self.type('echo "status:$?"')
        t = self.wait(r"^status:\d+$")
        return int(re.findall(r"^status:(\d+)$", t, re.M)[-1])

    # checks
    def check(self, cond, message):
        self.checks += 1
        if not cond:
            self.failed.append(message)
        return cond

    def check_screen(self, regex, message, timeout=8.0):
        self.checks += 1
        try:
            return self.wait(regex, timeout)
        except AssertionError as exc:
            self.failed.append("%s: %s" % (message, exc))
            return self.text()

    def close(self):
        self._tm("kill-server")
        shutil.rmtree(self.tmp, ignore_errors=True)


# --------------------------------------------------------------- rows

class Row:
    def __init__(self, rid, command, **kw):
        self.id = rid
        self.command = command
        self.kw = kw
        self.fn = None
        self.is_term = False     # a T row: the terminal keeps its shell (and directory) between rows

    def __repr__(self):
        return "Row(%s)" % self.id


def R(rid, command, **kw):
    """A command row. See the module doc for the keywords."""
    return Row(rid, command, **kw)


def K(rid, command, fn, **kw):
    """An interactive row on a pseudo-terminal. fn(k) drives the Terminal k and
    returns a dict with optional keys observed (status), diag (text)."""
    r = Row(rid, command, **kw)
    r.fn = fn
    return r


class Scenario:
    def __init__(self, name, lesson, rows, cwd="~/practice", user_cwd=None, root_cwd=None,
                 root_prepare=False, doc="", term=(80, 10), prepare_as="learner", term_as="learner", user="learner"):
        self.name = name              # admin/NAME in the catalog binding
        self.lesson = lesson          # the prepare.sh lesson that seeds the fixtures
        self.rows = rows
        self.cwd = cwd                # where the learner session starts
        self.root_cwd = root_cwd      # where the root session starts (if any root row)
        self.root_prepare = root_prepare
        self.term = term              # (columns, lines) of the pseudo-terminal
        self.prepare_as = prepare_as  # "learner" (strict) or "priv": who runs lab prepare
        self.term_as = term_as        # the pseudo-terminal's user: "learner" or "priv"
        self.user = user              # the user of an R row without as_user
        self.doc = doc


# ------------------------------------------------------------- running

def load_catalog(path):
    rows = {}
    with open(path) as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            cells = line.rstrip("\n").split("\t")
            d = dict(zip(header, cells))
            rows[d["id"]] = d
    return rows


def load_check(book):
    spec = importlib.util.spec_from_file_location("coverage_check", book + "/exercises/linux/coverage/check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def expand(path, user):
    return path.replace("~", home_of(user), 1) if path.startswith("~") else path


class Runner:
    def __init__(self, report, catalog, checker, log):
        self.report = report
        self.catalog = catalog
        self.checker = checker
        self.log = log
        self.counts = {"pass": 0, "fail": 0}
        self.covered = set()

    # ---- report
    def write(self, row, status, assertions, expected, observed, command, diag, scenario, seq, detail):
        command = re.sub(r"^(\S+?);", r"\1 ;", command)   # the checker reads the first word
        fields = [row, status, str(assertions), expected, str(observed), command, diag, scenario, str(seq), detail]
        fields = [str(f).replace("\t", " ").replace("\n", " ") for f in fields]
        with open(self.report, "a") as f:
            f.write("\t".join(fields) + "\n")
        self.counts["pass" if status == "pass" else "fail"] += 1
        self.log("%s %s %s" % (status.upper(), row, ("- " + detail) if status != "pass" else ""))

    # ---- one scenario
    def prepare(self, sc):
        """The reader's own commands: lab reset, then lab prepare admin LESSON."""
        for user in ([sc.prepare_as, "root"] if sc.root_prepare else [sc.prepare_as]):
            for cmd in (["lab", "reset"], ["lab", "prepare", "admin", sc.lesson]):
                rc, out, err = run_as(user, *cmd)
                if rc != 0:
                    raise RuntimeError("%s failed for %s: %s%s" % (" ".join(cmd), user, out, err))

    def run_scenario(self, sc):
        self.log("scenario %s (lesson %s, %d rows)" % (sc.name, sc.lesson, len(sc.rows)))
        sessions = {}
        term = None
        try:
            self.prepare(sc)
        except Exception as exc:
            for seq, row in enumerate(sc.rows, 1):
                self.fail_row(sc, seq, row, "scenario could not be prepared: %s" % exc)
            return
        try:
            for seq, row in enumerate(sc.rows, 1):
                if row.fn is not None:
                    if term is None:
                        term = Terminal(expand(row.kw.get("cwd", sc.cwd), "learner"), *sc.term, mode=sc.term_as)
                    if sc.term_as not in sessions:
                        sessions[sc.term_as] = Session(sc.term_as, expand(sc.cwd, "learner"))
                    term.side = sessions[sc.term_as]       # checks of a terminal row run here
                    self.run_keys(sc, seq, row, term)
                else:
                    user = row.kw.get("as_user", sc.user)
                    if user not in sessions:
                        cwd = (sc.root_cwd or "/root") if user == "root" else sc.cwd
                        sessions[user] = Session(user, expand(cwd, user))
                    self.run_command(sc, seq, row, sessions[user])
        finally:
            for s in sessions.values():
                s.close()
            if term:
                term.close()

    def fail_row(self, sc, seq, row, detail):
        cat = self.catalog.get(row.id, {})
        self.write(row.id, "fail", 0, cat.get("expected_status", "?"), "n/a", row.command, "", sc.name, seq, detail)

    def common_checks(self, row, cat, command, scenario=""):
        problems = []
        if row.id not in self.catalog:
            problems.append("no such catalog row")
            return problems
        command = re.sub(r"^(\S+?);", r"\1 ;", command)
        if not self.checker.related(command, cat["action"], ""):
            problems.append("command %r is unrelated to the action %r" % (command, cat["action"]))
        if cat.get("binding", "-") not in ("-", scenario):
            problems.append("scenario %r differs from the catalog binding %r" % (scenario, cat["binding"]))
        return problems

    def run_command(self, sc, seq, row, sess):
        cat = self.catalog.get(row.id)
        kw = row.kw
        fails = []
        n = 0
        if cat is None:
            return self.fail_row(sc, seq, row, "no such catalog row")
        self.covered.add(row.id)
        expected = cat["expected_status"]
        try:
            for line in kw.get("pre", ()):
                r = sess.exec(line, track=False)
                if r.rc != 0:
                    fails.append("setup %r failed (%d): %s" % (line, r.rc, r.err.strip()))
            for line in kw.get("pre_sh", ()):
                n += 1
                rc = sess.sh(line)
                if rc != 0:
                    fails.append("check before the command failed: %s" % line)
            r = sess.exec(row.command)
            n += 1
            want = kw.get("rc", expected)
            if want == "n/a":
                pass
            elif want == "nonzero":
                if r.rc == 0:
                    fails.append("status 0, expected a failure")
            elif r.rc != int(want):
                fails.append("status %d, expected %s (stderr: %s)" % (r.rc, want, r.err.strip()[:200]))
            if "out" in kw:
                n += 1
                if r.lines != list(kw["out"]):
                    fails.append("stdout %r != %r" % (r.lines[:12], list(kw["out"])[:12]))
            if "out_set" in kw:
                n += 1
                if sorted(r.lines) != sorted(kw["out_set"]):
                    fails.append("stdout lines %r != set %r" % (sorted(r.lines)[:12], sorted(kw["out_set"])[:12]))
            for pat in kw.get("out_re", ()):
                n += 1
                if not re.search(pat, r.out, re.M):
                    fails.append("stdout lacks %r (got %r)" % (pat, r.out[:200]))
            for text in kw.get("out_not", ()):
                n += 1
                if text in r.out:
                    fails.append("stdout must not hold %r" % text)
            if "err" in kw:
                n += 1
                if r.err.split("\n")[:-1] != list(kw["err"]):
                    fails.append("stderr %r != %r" % (r.err[:200], list(kw["err"])))
            for pat in kw.get("err_re", ()):
                n += 1
                if not re.search(pat, r.err, re.M):
                    fails.append("stderr lacks %r (got %r)" % (pat, r.err[:200]))
            diag = ""
            d = kw.get("diag")
            if d:
                n += 1
                stream, pat = ("err", d) if isinstance(d, str) else d
                text = r.err if stream == "err" else r.out
                m = re.search(pat, text, re.M)
                if not m:
                    fails.append("diagnostic %r not found in %s %r" % (pat, stream, text[:200]))
                else:
                    diag = next((l for l in text.split("\n") if pat and re.search(pat, l)), m.group(0)).strip()
            for line in kw.get("sh", ()):
                n += 1
                rc = sess.sh(line)
                if rc != 0:
                    fails.append("check failed: %s" % line)
            for fn in kw.get("py", ()):
                n += 1
                try:
                    ok = fn(r)
                except Exception as exc:  # a check that cannot run is a failed check
                    ok = False
                    fails.append("check raised %r" % exc)
                if not ok:
                    fails.append("python check failed: %s" % getattr(fn, "__doc__", None) or fn.__name__)
        except (TimeoutError, RuntimeError) as exc:
            fails.append(str(exc))
            r = Result()
            r.rc = "n/a"
            diag = ""
        for line in self.common_checks(row, cat, row.command, sc.name):
            fails.append(line)
        if n == 0:
            fails.append("no assertion was evaluated")
        if cat["kind"] == "error" and not diag:
            diag = (r.err.strip().split("\n") or [""])[0] or kw.get("diag_class", "")
        self.write(row.id, "fail" if fails else "pass", n, expected, r.rc, row.command, diag, sc.name, seq,
                   "; ".join(fails) if fails else kw.get("detail", ""))

    def run_keys(self, sc, seq, row, term):
        cat = self.catalog.get(row.id)
        if cat is None:
            return self.fail_row(sc, seq, row, "no such catalog row")
        self.covered.add(row.id)
        term.checks = 0
        term.failed = []
        term.catalog = self.catalog
        info = {}
        try:
            if not row.kw.get("cont", row.is_term):          # a new action starts at a clean prompt in its directory
                term.key("C-c")
                time.sleep(0.2)
                term.type("cd %s" % expand(row.kw.get("cwd", sc.cwd), "learner"))
                term.clear()
            info = row.fn(term) or {}
        except (AssertionError, RuntimeError) as exc:
            term.failed.append(str(exc))
        problems = list(term.failed)
        for line in self.common_checks(row, cat, row.command, sc.name):
            problems.append(line)
        if term.checks == 0:
            problems.append("no assertion was evaluated")
        observed = info.get("observed", "n/a")
        self.write(row.id, "fail" if problems else "pass", term.checks, cat["expected_status"], observed,
                   row.command, info.get("diag", ""), sc.name, seq, "; ".join(problems) if problems else info.get("detail", ""))


def load_scenarios(directory):
    import sys
    sys.path.insert(0, directory)
    out = []
    for name in sorted(os.listdir(directory)):
        if not name.endswith(".py") or name.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location("scn_" + name[:-3], os.path.join(directory, name))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out.extend(mod.SCENARIOS)
    return out


# ------------------------------------------------- command rows on a terminal

BARE_PROMPT = re.compile(PROMPT)


def term_command(k, row):
    """Type the command at the prompt of the real terminal, answer prompts, assert what shows.

    Keywords (besides those of R): answer = [(regex, text)] replies typed when the screen shows
    regex (once each); out_re / out_not / diag as for R on the text the command printed;
    sh = shell lines checked in the side session; py = [f(r)]; timeout = seconds."""
    kw = row.kw
    cat = k.catalog[row.id]
    for line in kw.get("pre", ()):
        k.side.exec(line, track=False)
    for line in kw.get("pre_sh", ()):
        k.check(k.side.sh(line) == 0, "check before the command failed: %s" % line)
    k.reset_screen()
    k.type(row.command)
    end = time.time() + kw.get("timeout", 90)
    answers = list(kw.get("answer", ()))
    echoed = False
    while True:
        hist = k.history()
        while hist and not hist[-1]:
            hist.pop()
        text = "\n".join(hist)
        if not echoed and row.command[:60] in text:
            echoed = True
        for a in list(answers):
            if re.search(a[0], hist[-1] if hist else "", re.M):
                k.type(a[1])
                answers.remove(a)
        if echoed and hist and BARE_PROMPT.match(hist[-1]) and len(hist) > 1:
            break
        if time.time() > end:
            k.check(False, "the command did not finish within %ds; screen:\n%s" % (kw.get("timeout", 90), "\n".join(hist[-12:])))
            return {}
        time.sleep(0.15)
    start = next(i for i, l in enumerate(hist) if row.command[:60] in l)
    r = Result()
    r.out = "\n".join(hist[start + 1:-1]) + "\n"
    r.err = ""
    r.session = k.side
    r.command = row.command
    r.rc = k.status()
    want = kw.get("rc", cat["expected_status"])
    k.check(want == "n/a" or (r.rc != 0 if want == "nonzero" else r.rc == int(want)),
            "status %s, expected %s; output:\n%s" % (r.rc, want, r.out[-400:]))
    for pat in kw.get("out_re", ()):
        k.check(re.search(pat, r.out, re.M), "output lacks %r; output:\n%s" % (pat, r.out[-600:]))
    for text in kw.get("out_not", ()):
        k.check(text not in r.out, "output must not hold %r" % text)
    diag = ""
    if kw.get("diag"):
        m = re.search(kw["diag"], r.out, re.M)
        k.check(m, "diagnostic %r not found; output:\n%s" % (kw["diag"], r.out[-400:]))
        if m:
            diag = next((l for l in r.out.split("\n") if re.search(kw["diag"], l)), m.group(0)).strip()
    for line in kw.get("sh", ()):
        k.check(k.side.sh(line) == 0, "check failed: %s" % line)
    for fn in kw.get("py", ()):
        try:
            ok = fn(r)
        except Exception as exc:
            ok = False
        k.check(ok, "python check failed: %s" % (getattr(fn, "__doc__", None) or getattr(fn, "__name__", "?")))
    return {"observed": r.rc, "diag": diag}


def T(rid, command, **kw):
    """A command row on the real terminal. See term_command."""
    r = Row(rid, command, **kw)
    r.is_term = True
    r.fn = lambda k, r=r: term_command(k, r)
    return r
