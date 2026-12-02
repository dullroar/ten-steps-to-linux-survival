#!/usr/bin/env python3
"""Runner of the editor lab replay. Run me when: replay.sh calls it (as root, in the lab container).

Usage: runner.py REPORT

For each scenario of scenarios.py it resets the practice root (the workspace.sh reset that
`lab reset` runs), applies the lessons (labs/editor/prepare.sh, the same script the reader runs as
`lab prepare editor LESSON`), then runs the rows in catalog order.

Two kinds of row:

* Plain rows (`R(id, ...)`): the printed shell command, run in ONE persistent Bash of the learner
  (strict: no capabilities, no_new_privs, clean environment), so the directory and the files carry
  from row to row. Stdout, stderr and the exit status are captured separately and asserted, then the
  files it changed.
* Editor rows (`K(id, fn, ...)`): a real pseudo-terminal runs the reader's login Bash (TERM
  xterm-256color, 24x80, the reader's ~/.bashrc and the image's Vim start-up files). The row's
  function types the printed command and keys into it (vt.py: realistic pacing, a pyte screen
  model) and asserts the SCREEN (buffer rows, cursor, ruler, mode indicator, message line), the
  FILE BYTES on disk and the editor's exit status (`echo rc=$?` typed at the prompt). A row whose
  keys leave the editor open is finished when the session ends: its observed status is the exit
  status of the editor session its keys ran in.

The report has one line per row with the number of assertions that were evaluated.
"""
import os
import re
import select
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import vt  # noqa: E402

BOOK = os.environ.get("LAB_BOOK", "/book")
PRACTICE = os.environ.get("LAB_PRACTICE", "/home/learner/practice")
LIB = BOOK + "/exercises/linux/env/lib.sh"
CATALOG = BOOK + "/exercises/linux/coverage/catalog/editor.tsv"
LAB_PREPARE = HERE + "/prepare.sh"
BOUND = {"exercise", "error", "script", "keys", "variation", "check"}
ROW_TIMEOUT = 60
PROMPT = "learner@lab:~/practice$"
READER_TERM = "xterm-256color"

HEADER = "row\tstatus\tassertions\texpected_status\tobserved_status\tcommand\tdiagnostic\tscenario\tseq\tdetail"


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


def chapter_lines(name):
    with open(os.path.join(BOOK, name), encoding="utf-8") as fh:
        return fh.read().split("\n")


def strip_prompt(line):
    return re.sub(r"^(~ )?[$%] ", "", line, count=1)


def printed_command(row):
    """The command text of a `#cmd` row, read from the chapter at its current locator."""
    m = re.match(r"^(.+\.md):(\d+)(?:-(\d+))?#cmd$", row["cur_loc"])
    if not m:
        return None
    s = int(m.group(2))
    e = int(m.group(3) or s)
    lines = chapter_lines(m.group(1))[s - 1:e]
    lines[0] = strip_prompt(lines[0])
    return "\n".join(lines)


# ------------------------------------------------------------------ the learner session (plain rows)

class Session:
    """One persistent Bash as the learner. Every command runs inside a brace group, so
    `cd` and variables persist; stdout, stderr and the status go to files."""

    def __init__(self):
        self.cap = tempfile.mkdtemp(prefix="lab-editor-")
        os.chmod(self.cap, 0o777)
        self.n = 0
        self.proc = subprocess.Popen(
            ["bash", "-c", ". %s; lab_learner bash --noprofile --norc" % LIB],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            cwd="/", env=dict(os.environ, LAB_PRACTICE=PRACTICE, LAB_BOOK=BOOK),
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
        """Silent state positioning (cd, cleanup). Returns the status."""
        return self._exec(cmd)[0]

    def close(self):
        try:
            self._send("exit\n")
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()
        for f in os.listdir(self.cap):
            os.unlink(os.path.join(self.cap, f))
        os.rmdir(self.cap)


def as_learner(args, **kw):
    return subprocess.run(
        ["bash", "-c", '. %s; lab_learner "$@"' % LIB, "x"] + args,
        cwd="/", env=dict(os.environ, LAB_PRACTICE=PRACTICE, LAB_BOOK=BOOK),
        capture_output=True, text=True, timeout=120, **kw)


def reset_practice():
    r = as_learner(["bash", BOOK + "/exercises/linux/workspace.sh", "reset"])
    if r.returncode != 0:
        raise RuntimeError("workspace reset failed: " + r.stderr)


def lesson(name):
    r = as_learner(["bash", "-c", 'cd "$LAB_PRACTICE" && bash "$0" "$1"', LAB_PREPARE, name])
    if r.returncode != 0:
        raise RuntimeError("prepare.sh %s failed: %s" % (name, r.stderr))


def read_bytes(name):
    """File bytes as the learner sees them on disk (read as root: the check is on content)."""
    with open(os.path.join(PRACTICE, name), "rb") as fh:
        return fh.read()


# ------------------------------------------------------------------ rows and assertions

class Row:
    def __init__(self, id, **kw):
        self.id = id
        self.kw = kw


def R(id, **kw):
    """A plain row: the printed shell command in the learner session."""
    return Row(id, **kw)


def K(id, fn, **kw):
    """An editor row: `fn(c)` types into the real editor on a PTY and asserts what the reader sees."""
    return Row(id, keys=fn, **kw)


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


def lines_of(text):
    return text.split("\n")[:-1] if text.endswith("\n") else text.split("\n") if text else []


def evaluate(row, cat, session, rc, out, err, cwd_after, res):
    kw = row.kw
    want_rc = kw.get("st")
    if want_rc is None:
        s = cat["expected_status"]
        want_rc = int(s) if s.isdigit() else 0
    res.eq(rc, want_rc, "exit status")
    if "out" in kw:
        res.eq(out, kw["out"], "stdout")
    if "has" in kw:
        for s in kw["has"]:
            res.check(s in out, "stdout lacks %r (got %r)" % (s, out))
    if "re" in kw:
        res.check(re.fullmatch(kw["re"], out, re.S) is not None, "stdout %r does not match %r" % (out, kw["re"]))
    if "err" in kw:
        res.eq(err, kw["err"], "stderr")
    elif "errre" in kw:
        res.check(re.fullmatch(kw["errre"], err, re.S) is not None, "stderr %r does not match %r" % (err, kw["errre"]))
    else:
        res.eq(err, "", "stderr is empty")
    for cmd, want in kw.get("probes", []):
        prc, pout, perr = session.probe(cmd)
        res.check(prc == 0 and pout == want,
                  "probe %r: status %s, got %r (stderr %r), want %r" % (cmd, prc, pout, perr, want))
    if "pwd" in kw:
        res.eq(cwd_after, PRACTICE if kw["pwd"] == "." else PRACTICE + "/" + kw["pwd"], "working directory afterwards")


# ------------------------------------------------------------------ editor rows

class Scenario:
    """Per-scenario state: the plain session, the PTY terminal and the rows waiting for the editor to exit."""

    def __init__(self, name, session, report):
        self.name = name
        self.session = session
        self.report = report
        self.term = None
        self.editor_open = False
        self.waiting = []          # rows whose keys left the editor open: (row, cat, res, cmd, seq)
        self.fails = 0
        self.total = 0

    def tty(self):
        if self.term is None:
            env = dict(os.environ, TERM=READER_TERM, LAB_PRACTICE=PRACTICE, LAB_BOOK=BOOK)
            self.term = vt.Term(["bash", "-c", ". %s; cd %s; lab_learner bash -l" % (LIB, PRACTICE)], "/", env)
            if not self.term.wait(lambda t: t.at_prompt(PROMPT), timeout=15):
                raise RuntimeError("the reader's login shell showed no prompt: %r" % self.term.text()[-200:])
        return self.term

    def close_tty(self):
        if self.term is not None:
            self.term.close()
            self.term = None


class Ctx:
    """What an editor row's function works with."""

    def __init__(self, scen, res, cat):
        self.scen = scen
        self.res = res
        self.cat = cat
        self._t = None
        self.rc = None            # exit status of the editor session that ended in this row
        self.sessions = []
        self.diag = ""

    @property
    def t(self):
        if self._t is None:
            self._t = self.scen.tty()
        return self._t

    # ---- plain commands in the learner session -----------------------------------------
    def sh(self, cmd):
        """A plain shell command in the (non-PTY) learner session: (status, stdout, stderr)."""
        rc, out, err, _ = self.scen.session.run(cmd)
        return rc, out, err

    # ---- the PTY shell -----------------------------------------------------------------
    def shell(self, line, timeout=20):
        """Type a command line at the reader's prompt, wait for the prompt, return the output lines."""
        t = self.t
        if not t.wait(lambda t: t.at_prompt(PROMPT), timeout=10):
            self.res.check(False, "no shell prompt before %r: %r" % (line, t.text()[-160:]))
            return []
        t.send(line + "\r", pace=0.01)
        t.pump(quiet=0.1, limit=0.5)
        ok = t.wait(lambda t: t.at_prompt(PROMPT), timeout=timeout)
        self.res.check(ok, "the shell prompt came back after %r" % line)
        return t.output_after(PROMPT + " " + line, PROMPT)

    def status_of_last(self):
        """`echo rc=$?` at the prompt: the exit status of the last command."""
        out = self.shell('echo rc=$?')
        for l in reversed(out):
            m = re.fullmatch(r"rc=(\d+)", l)
            if m:
                return int(m.group(1))
        self.res.check(False, "no rc= line after echo rc=$?: %r" % out)
        return -1

    # ---- the editor --------------------------------------------------------------------
    def open(self, line, wait="vim"):
        """Type the printed command (`vi word.txt`, `view ...`, `nano ...`) at the reader's prompt and wait
        for the editor's own screen: Vim's ruler, or nano's title bar."""
        t = self.t
        if not t.wait(lambda t: t.at_prompt(PROMPT), timeout=10):
            self.res.check(False, "no shell prompt before %r: %r" % (line, t.text()[-160:]))
            return
        t.send(line + "\r", pace=0.01)
        if wait == "vim":
            ok = t.wait(lambda t: t.alt is not None and re.search(RULER, t.status()) is not None, timeout=10)
        else:
            ok = t.wait(lambda t: t.alt is not None and "GNU nano" in t.row(0), timeout=10)
        self.res.check(ok, "%r opened the editor screen: %r" % (line, t.text()[-200:]))
        self.scen.editor_open = ok
        return ok

    def type(self, keys):
        self.t.send(keys)

    def esc(self):
        self.t.send(vt.ESC)

    def exits(self, want=0, what="the editor"):
        """The editor has quit: the shell prompt is back and `$?` is the editor's exit status."""
        t = self.t
        ok = t.wait(lambda t: t.alt is None and t.at_prompt(PROMPT), timeout=12)
        self.res.check(ok, "%s ended and the prompt came back: %r" % (what, t.text()[-200:]))
        self.scen.editor_open = not ok
        rc = self.status_of_last() if ok else -1
        self.res.eq(rc, want, "exit status of %s" % what)
        self.rc = rc
        self.sessions.append(rc)
        return rc

    def screen_tail(self):
        return self.t.text()[-300:]

    # ---- assertions on the screen ------------------------------------------------------
    def expect(self, pred, what, timeout=5.0):
        ok = self.t.wait(pred, timeout=timeout)
        self.res.check(ok, "%s | screen: %r" % (what, self.t.text()[:400] + " ... " + self.t.status()))
        return ok

    def buf(self, lines, what="buffer"):
        """The buffer rows on the screen are exactly `lines`; the next row is the `~` filler."""
        want = list(lines)

        def pred(t):
            L = t.lines()
            if L[:len(want)] != want:
                return False
            return len(want) >= len(L) - 1 or L[len(want)] == "~"

        self.expect(pred, "%s is %r" % (what, want))

    def ruler(self):
        m = re.search(RULER, self.t.status())
        if not m:
            return None
        return int(m.group(1)), int(m.group(2))

    def at(self, line, col, what="cursor", cell=None):
        """Vim's ruler says line,col and the terminal cursor sits at that screen cell
        (`cell` = (row, column) when it is not (line-1, col-1): the empty buffer says 0,0-1)."""
        self.expect(lambda t: self.ruler() == (line, col), "%s: ruler %d,%d (is %s)" % (what, line, col, self.ruler()))
        y, x = self.t.cursor()
        self.res.eq((y, x), cell or (line - 1, col - 1), "%s: screen cursor (row, column)" % what)

    def msg(self, rx, what="message line"):
        """The bottom line starts with text matching `rx` (the ruler follows at the right)."""
        self.expect(lambda t: re.match(rx, t.status()) is not None, "%s matches %r" % (what, rx))

    def mode(self, name):
        """Vim's mode indicator: '-- INSERT --' (name 'INSERT'), '-- REPLACE --', or None for command mode."""
        if name:
            self.expect(lambda t: t.status().startswith("-- %s --" % name), "mode indicator -- %s --" % name)
        else:
            self.expect(lambda t: not re.match(r"-- \w+ --", t.status()), "no mode indicator (command mode)")

    def screen_has(self, text, what=""):
        self.expect(lambda t: text in t.text(), "screen shows %r %s" % (text, what))

    def screen_lacks(self, text, what=""):
        self.res.check(text not in self.t.text(), "screen does not show %r %s" % (text, what))

    # ---- assertions on the disk --------------------------------------------------------
    def file(self, name, data):
        try:
            got = read_bytes(name)
        except OSError as exc:
            got = repr(exc).encode()
        self.res.eq(got, data, "bytes of %s on disk" % name)

    def missing(self, name):
        self.res.check(not os.path.exists(os.path.join(PRACTICE, name)), "%s does not exist" % name)

    def quit_all(self):
        """Leave the editor whatever state it is in (cleanup after a failed row)."""
        t = self.t
        if t.alt is not None:
            t.send(vt.ESC)
            t.send(vt.ESC)
            t.send(":q!\r")
            t.wait(lambda t: t.alt is None and t.at_prompt(PROMPT), timeout=5)
        self.scen.editor_open = t.alt is not None


RULER = r"(\d+),(\d+)(?:-\d+)?\s+(?:All|Top|Bot|\d+%)\s*$"


def write_report(path, cells):
    cells = [c.replace("\t", " ").replace("\n", " ") for c in cells]
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("\t".join(cells) + "\n")


def related_command(cat, cmd):
    """The report's command must begin with a word of the row's action (check.py `related`). When the
    keys begin with a symbol the checker splits away (`$`, `13|`), prefix the first word of the action."""
    def first(c):
        m = re.match(r"^(\S+)", c.strip())
        return os.path.basename(m.group(1)) if m else ""
    tokens = [os.path.basename(t) for t in re.split(r"[\s|;&()`$<>]+", cat["action"]) if t]
    tokens = [t for t in tokens if t]
    if first(cmd) and first(cmd) in tokens:
        return cmd
    if not tokens:
        return cmd                      # check.py cannot relate any command to this action (see the README)
    return "%s [%s]" % (tokens[0], cmd)


def finish_row(scen, cat, res, cmd, seq, rc, diag=""):
    cmd = related_command(cat, cmd)
    ok = not res.fails and res.n > 0
    detail = "; ".join(res.fails)[:900]
    write_report(scen.report, [cat["id"], "pass" if ok else "fail", str(res.n), cat["expected_status"],
                               str(rc) if rc is not None and rc >= 0 else "n/a", cmd, diag,
                               "editor/" + scen.name, str(seq), detail])
    scen.total += 1
    if not ok:
        scen.fails += 1
        sys.stderr.write("FAIL %s: %s\n" % (cat["id"], detail))


def run_plain_row(scen, row, seq):
    session = scen.session
    kw = row.kw
    cat = BY_ID[row.id]
    res = Result()
    out = err = ""
    rc = -1
    cmd = kw.get("cmd") or printed_command(cat) or cat["action"]
    shown = cmd
    try:
        if "lesson" in kw:
            lesson(kw["lesson"])
        if kw.get("pre"):
            r_pre = session.quiet(kw["pre"])
            if r_pre != 0:
                res.check(False, "setup step %r failed with %s" % (kw["pre"], r_pre))
        if "cwd" in kw:
            want = PRACTICE if kw["cwd"] == "." else os.path.join(PRACTICE, kw["cwd"])
            session.quiet("cd %s" % want)
        rc, out, err, cw = session.run(cmd)
        evaluate(row, cat, session, rc, out, err, cw, res)
        for fn, want in kw.get("files", []):
            try:
                got = read_bytes(fn)
            except OSError as exc:
                got = repr(exc).encode()
            res.eq(got, want, "bytes of %s on disk" % fn)
        if kw.get("post"):
            session.quiet(kw["post"])
    except Exception as exc:  # a broken session fails the row, never passes it
        res.check(False, "exception: %r" % (exc,))
    diag = ""
    if cat["kind"] == "error" or kw.get("diag"):
        first = next((l for l in err.split("\n") if l.strip()), "")
        diag = first or kw.get("diag", "")
    shown = " ; ".join(l.strip() for l in shown.split("\n"))
    if res.fails:
        res.fails.append("stdout=%r stderr=%r" % (out[:300], err[:200]))
        res.n = max(res.n, 1)
    finish_row(scen, cat, res, shown, seq, rc if rc >= 0 else None, diag)


def run_keys_row(scen, row, seq):
    cat = BY_ID[row.id]
    kw = row.kw
    res = Result()
    ctx = None
    try:
        if "lesson" in kw:
            lesson(kw["lesson"])
        if kw.get("pre"):
            if scen.session.quiet(kw["pre"]) != 0:
                res.check(False, "setup step %r failed" % kw["pre"])
        if not kw.get("keep_viminfo") and not scen.editor_open:
            # Vim remembers the cursor of each file in ~/.viminfo and reopens it there. A row whose start state
            # is a first open starts without that memory (the README explains it).
            scen.session.quiet("rm -f ~/.viminfo")
        ctx = Ctx(scen, res, cat)
        kw["keys"](ctx)
    except Exception as exc:
        import traceback
        res.check(False, "exception: %r %s" % (exc, traceback.format_exc()[-300:].replace("\n", " | ")))
    cmd = kw.get("cmd", cat["action"])
    diag = ""
    if cat["kind"] == "error" or kw.get("diag"):
        diag = kw.get("diag", "")
    rc = ctx.rc if ctx is not None else None
    if scen.editor_open and ctx is not None and not res.fails:
        # the keys left the editor open: the row ends with the session
        scen.waiting.append((cat, res, cmd, seq, diag))
        return
    if scen.editor_open and ctx is not None:
        ctx.quit_all()
    # the row ended; it also ends the rows that were waiting for this session
    status = rc
    if status is None and not scen.waiting:
        res.check(False, "the row ran no command with an exit status")
    for wcat, wres, wcmd, wseq, wdiag in scen.waiting:
        if res.fails and not wres.fails:
            wres.fails.append("the session it ran in failed later: %s" % "; ".join(res.fails)[:200])
        wres.check(status == 0, "exit status of the editor session its keys ran in is %s" % status)
        finish_row(scen, wcat, wres, wcmd, wseq, status, wdiag)
    scen.waiting = []
    finish_row(scen, cat, res, cmd, seq, status, diag)


def main():
    report = sys.argv[1]
    with open(report, "w", encoding="utf-8") as fh:
        fh.write(HEADER + "\n")
    import scenarios
    seen = set()
    fails = 0
    total = 0
    only = os.environ.get("LAB_EDITOR_ONLY")           # development: run the named scenarios only
    for sc in scenarios.SCENARIOS:
        if only and sc["name"] not in only.split(","):
            continue
        reset_practice()
        for name in sc.get("lessons", []):
            lesson(name)
        last = -1
        scen = Scenario(sc["name"], Session(), report)
        try:
            for seq, row in enumerate(sc["rows"], 1):
                if row.id in seen:
                    raise RuntimeError("row %s is in two scenarios" % row.id)
                seen.add(row.id)
                if INDEX[row.id] < last:
                    raise RuntimeError("scenario %s: %s is out of catalog order" % (sc["name"], row.id))
                last = INDEX[row.id]
                if "keys" in row.kw:
                    run_keys_row(scen, row, seq)
                else:
                    run_plain_row(scen, row, seq)
            for wcat, wres, wcmd, wseq, wdiag in scen.waiting:
                wres.check(False, "the editor session never ended")
                finish_row(scen, wcat, wres, wcmd, wseq, None, wdiag)
            scen.waiting = []
            if scen.session.noise.strip():
                sys.stderr.write("note: the session printed outside the rows: %r\n" % scen.session.noise[:300])
        finally:
            scen.session.close()
            scen.close_tty()
        total += scen.total
        fails += scen.fails
    bound = {r["id"] for r in CATALOG_ROWS if r["kind"] in BOUND}
    missing = sorted(bound - seen)
    sys.stderr.write("replay editor: %d rows run, %d failed, %d bound rows without a scenario%s\n" % (
        total, fails, len(missing), (": " + " ".join(missing)) if missing else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
