#!/usr/bin/env python3
"""Runner of the search lab replay. Run me when: replay.sh calls it (as root, in the lab container).

Usage: runner.py REPORT

For each scenario of scenarios.py it resets the practice root (the workspace.sh reset
that `lab reset` runs), applies the lessons (labs/search/prepare.sh, the same script the
reader runs as `lab prepare search LESSON`), opens ONE persistent Bash session as the
learner (strict: no capabilities, no_new_privs, clean environment, LANG=en_US.UTF-8) and
runs the rows in catalog order in that session, so the working directory and the files
carry from row to row exactly as at the reader's prompt.

Each row runs the printed command. For a row whose catalog locator is a command line
(`#cmd`), the command is read from the chapter in /book at that line, so the book text
itself is what runs. For a Try it, Check or Variation marker or a prose action the table
gives the command. Stdout, stderr and the exit status are captured separately, and the
row is asserted on all three, then on the files it changed. The report has one line per
row with the number of assertions that were evaluated.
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

BOOK = os.environ.get("LAB_BOOK", "/book")
PRACTICE = os.environ.get("LAB_PRACTICE", "/home/learner/practice")
LIB = BOOK + "/exercises/linux/env/lib.sh"
CATALOG = BOOK + "/exercises/linux/coverage/catalog/search.tsv"
LAB_PREPARE = HERE + "/prepare.sh"
BOUND = {"exercise", "error", "script", "keys", "variation", "check"}
ROW_TIMEOUT = 60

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


def printed_block(spec):
    """(FIRST_ID, LAST_ID): the prompted lines of a Try it fence from the first row's start line
    to the last row's end line, as one command list (continuation lines kept)."""
    a, b = BY_ID[spec[0]], BY_ID[spec[1]]
    ma = re.match(r"^(.+\.md):(\d+)(?:-(\d+))?#cmd$", a["cur_loc"])
    mb = re.match(r"^(.+\.md):(\d+)(?:-(\d+))?#cmd$", b["cur_loc"])
    s, e = int(ma.group(2)), int(mb.group(3) or mb.group(2))
    out = []
    for line in chapter_lines(ma.group(1))[s - 1:e]:
        out.append(strip_prompt(line) if re.match(r"^(~ )?[$%] ", line) else line)
    return "\n".join(out)


# ------------------------------------------------------------------ the learner session

class Session:
    """One persistent Bash as the learner. Every command runs inside a brace group, so
    `cd` and variables persist; stdout, stderr and the status go to files."""

    def __init__(self):
        self.cap = tempfile.mkdtemp(prefix="lab-search-")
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


# ------------------------------------------------------------------ rows and assertions

class Row:
    def __init__(self, id, **kw):
        self.id = id
        self.kw = kw


def R(id, **kw):
    return Row(id, **kw)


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
    # stdout
    if "out" in kw:
        res.eq(out, kw["out"], "stdout")
    if "set" in kw:
        res.eq(sorted(lines_of(out)), sorted(kw["set"]), "stdout lines (any order)")
    if "has" in kw:
        for s in kw["has"]:
            res.check(s in out, "stdout lacks %r (got %r)" % (s, out))
    if "hasnot" in kw:
        for s in kw["hasnot"]:
            res.check(s not in out, "stdout holds %r" % s)
    if "re" in kw:
        res.check(re.fullmatch(kw["re"], out, re.S) is not None, "stdout %r does not match %r" % (out, kw["re"]))
    # stderr: empty unless the row says what it holds
    if "err" in kw:
        res.eq(err, kw["err"], "stderr")
    elif "errset" in kw:
        res.eq(sorted(lines_of(err)), sorted(kw["errset"]), "stderr lines (any order)")
    elif "errre" in kw:
        res.check(re.fullmatch(kw["errre"], err, re.S) is not None, "stderr %r does not match %r" % (err, kw["errre"]))
    else:
        res.eq(err, "", "stderr is empty")
    for desc, ok in (kw["fn"](out, err, rc) if "fn" in kw else []):
        res.check(ok, desc)
    # state after the command: each probe is a check command and its exact stdout
    for cmd, want in kw.get("probes", []):
        prc, pout, perr = session.probe(cmd)
        res.check(prc == 0 and pout == want,
                  "probe %r: status %s, got %r (stderr %r), want %r" % (cmd, prc, pout, perr, want))
    if "pwd" in kw:
        res.eq(cwd_after, PRACTICE if kw["pwd"] == "." else PRACTICE + "/" + kw["pwd"],
               "working directory afterwards")


def run_row(row, scen_name, seq, session, report_file, extra_status):
    kw = row.kw
    cat = BY_ID[row.id]
    res = Result()
    out = err = ""
    rc = -1
    cmd = kw.get("cmd")
    if cmd is None and "block" in kw:
        cmd = printed_block(kw["block"])
    if cmd is None:
        cmd = printed_command(cat) or cat["action"]
    try:
        if "lesson" in kw:
            lesson(kw["lesson"])
        if kw.get("pre"):
            res_pre = session.quiet(kw["pre"])
            if res_pre != 0:
                res.check(False, "setup step %r failed with %s" % (kw["pre"], res_pre))
        if "cwd" in kw:
            want = PRACTICE if kw["cwd"] == "." else os.path.join(PRACTICE, kw["cwd"])
            session.quiet("cd %s" % want)
            _, pw, _, cw = session.run("pwd")
            res.eq(pw.strip(), want, "starting directory")
        rc, out, err, cw = session.run(cmd)
        evaluate(row, cat, session, rc, out, err, cw, res)
        if kw.get("post"):
            session.quiet(kw["post"])
    except Exception as exc:  # a broken session fails the row, never passes it
        res.check(False, "exception: %r" % (exc,))
    ok = not res.fails and res.n > 0
    diag = ""
    if cat["kind"] == "error" or kw.get("diag"):
        first = next((l for l in err.split("\n") if l.strip()), "")
        diag = first or kw.get("diag", "")
    one_line = " ; ".join(l.strip() for l in cmd.split("\n"))
    detail = "; ".join(res.fails)[:900]
    if not ok:
        detail += " | stdout=%r stderr=%r" % (out[:400], err[:300])
    write_report(report_file, [cat["id"], "pass" if ok else "fail", str(res.n), cat["expected_status"],
                               str(rc) if rc >= 0 else "n/a", one_line, diag, "search/" + scen_name,
                               str(seq), detail])
    if not ok:
        sys.stderr.write("FAIL %s: %s\n" % (row.id, detail))
    return ok


def write_report(path, cells):
    cells = [c.replace("\t", " ").replace("\n", " ") for c in cells]
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("\t".join(cells) + "\n")


def run_keys_row(row, scen_name, seq, report_file):
    """Interactive row on a real PTY: the reader's login-like interactive Bash (startup file,
    TERM), then the keys of the row. kw['keys'] is a function (pexpect child, Result) -> command text."""
    cat = BY_ID[row.id]
    res = Result()
    rc = -1
    cmd = row.kw["cmd"]
    try:
        import pexpect
        env = dict(os.environ, TERM=os.environ.get("TERM", "xterm") or "xterm", LAB_PRACTICE=PRACTICE, LAB_BOOK=BOOK)
        child = pexpect.spawn("bash", ["-c", ". %s; cd %s 2>/dev/null; lab_learner bash -i" % (LIB, PRACTICE)],
                              env=env, encoding="utf-8", timeout=20, dimensions=(24, 100), cwd="/")
        try:
            rc = row.kw["keys"](child, res)
        finally:
            child.close(force=True)
    except Exception as exc:
        res.check(False, "exception: %r" % (exc,))
    ok = not res.fails and res.n > 0
    write_report(report_file, [cat["id"], "pass" if ok else "fail", str(res.n), cat["expected_status"],
                               str(rc) if rc >= 0 else "n/a", cmd, "", "search/" + scen_name, str(seq),
                               "; ".join(res.fails)[:900]])
    if not ok:
        sys.stderr.write("FAIL %s: %s\n" % (row.id, "; ".join(res.fails)))
    return ok


def main():
    report = sys.argv[1]
    with open(report, "w", encoding="utf-8") as fh:
        fh.write(HEADER + "\n")
    import scenarios
    seen = set()
    fails = 0
    total = 0
    for sc in scenarios.SCENARIOS:
        reset_practice()
        for name in sc.get("lessons", []):
            lesson(name)
        last = -1
        session = Session()
        try:
            for seq, row in enumerate(sc["rows"], 1):
                if row.id in seen:
                    raise RuntimeError("row %s is in two scenarios" % row.id)
                seen.add(row.id)
                if INDEX[row.id] < last:
                    raise RuntimeError("scenario %s: %s is out of catalog order" % (sc["name"], row.id))
                last = INDEX[row.id]
                if "keys" in row.kw:
                    ok = run_keys_row(row, sc["name"], seq, report)
                else:
                    ok = run_row(row, sc["name"], seq, session, report, None)
                total += 1
                fails += 0 if ok else 1
            for cmd in sc.get("cleanup", []):
                session.quiet(cmd)
            if session.noise.strip():
                sys.stderr.write("note: the session printed outside the rows: %r\n" % session.noise[:300])
        finally:
            session.close()
    bound = {r["id"] for r in CATALOG_ROWS if r["kind"] in BOUND}
    missing = sorted(bound - seen)
    sys.stderr.write("replay search: %d rows run, %d failed, %d bound rows without a scenario%s\n" % (
        total, fails, len(missing), (": " + " ".join(missing)) if missing else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
