"""Scenario table of the operations lab (Step08.md, Step09.md). Run me when: runner.py imports it.

One scenario is an ordered list of rows. The runner resets ~/practice, applies the scenario's
lessons (prepare.sh), opens one session of the scenario's kind and runs the rows in this order, so
the directory, files, background jobs and `$!` carry over. Rows are listed in catalog order.

Scenario fields: name, session (pipe | tty | root), lessons, rows, cleanup, size (term rows).

Row constructors (runner.py):
  R(id, ...)  pipe session: stdout, stderr and status apart
  T(id, ...)  interactive Bash on a pseudo-terminal: merged terminal text, job notices apart
  S(id, ...)  root session (the book's # prompt)
  K(id, fn)   full-screen program in tmux; fn(term, res) drives keys and reads the screen

Row fields (all optional except the id):
  cmd     the command; default: the command read from the chapter at the row's locator (#cmd, one-line
          #fence rows) or else the catalog `action`
  steps   a list of commands run one after another (a Try it block); a step may be (command, hook)
          where hook(session, rc, out) runs after it. rc_of picks the step that is the row's own command
  unprinted  steps that are not printed in the chapter (the reader chooses them)
  cwd     directory (below ~/practice) to be in before the command; pre/post: silent positioning
  lesson  a prepare.sh lesson to apply before the command
  st      expected exit status (default: the catalog's, or 0 for n/a; `nonzero` is any failure)
  out     exact stdout; set: stdout lines in any order; has/hasnot: substrings; re: regex; nlines
  err     exact stderr; errre: regex (default: stderr must be empty; not for tty rows)
  fn      function (run) -> [(description, ok)] for variable output
  probes  [(shell command, exact stdout)] run after the command
  diag    the diagnostic recorded for an intended error whose stderr is empty
"""
import os
import re

import runner
from runner import R, T, S, K, pids, alive, wait_until, lines_of

STATE = {}


# ------------------------------------------------------------------ helpers

PS_LINE = re.compile(r"^\s*(\d+) (\S+)\s+(\d\d:\d\d:\d\d) ( *)(\S.*)$")


def ps_rows(text):
    """Parse ps output into [(pid, tty, indent, cmd)] (header and unmatched lines dropped)."""
    rows = []
    for l in lines_of(text):
        m = PS_LINE.match(l)
        if m:
            rows.append((int(m.group(1)), m.group(2), len(m.group(4)), m.group(5)))
    return rows


def ps_header(text):
    ls = lines_of(text)
    return bool(ls) and re.fullmatch(r"\s*PID TTY\s+TIME CMD", ls[0]) is not None


def last_pid(session):
    """The PID in $! of the interactive shell."""
    rc, out, _ = session.probe("echo $!")
    return int(out.strip().split("\n")[-1])


def shell_pid(session):
    rc, out, _ = session.probe("echo $$")
    return int(out.strip().split("\n")[-1])


def parent_of(pid):
    with open("/proc/%d/stat" % pid) as f:
        return int(f.read().rsplit(")", 1)[1].split()[1])


def gone(name):
    return lambda session, rc, out: STATE.__setitem__("gone_" + name, wait_until(lambda: pids(name) == [], 5))


def settle_sleep(session, rc, out):
    """Bounded wait until no sleep process is left (the shell reaped the child)."""
    STATE["gone"] = wait_until(lambda: pids("sleep") == [], 5)


def kill_and_flush(session, rc, out):
    """After a kill: wait until the child is gone, then press Enter so the shell prints its notice."""
    STATE["gone"] = wait_until(lambda: pids("sleep") == [], 5)
    _, text, _, _ = session.run("")
    STATE["flush"] = text


def note_sleeps(session):
    """Silent check before a row: remember which sleep processes already run."""
    STATE["before"] = pids("sleep")


# ------------------------------------------------------------------ scenario: process (rows 001-019)

def check_001(run):
    out = run.out
    m = re.fullmatch(r"\s*PID TTY\s+TIME CMD\n\s*\d+ (pts/\d+)\s+\d\d:\d\d:\d\d bash\n\s*\d+ (pts/\d+)\s+\d\d:\d\d:\d\d ps\n", out)
    return [("header PID TTY TIME CMD, then bash and ps on the same pts", m is not None and m.group(1) == m.group(2))]


def umbrella_002(run):
    (c1, rc1, o1, _), (c2, rc2, o2, _), (c3, rc3, o3, _) = run.steps
    m = re.fullmatch(r"\[1\] (\d+)\n", o1)
    pid = int(m.group(1)) if m else -1
    r2 = ps_rows(o2)
    r3 = ps_rows(o3)
    sl = [r for r in r3 if r[0] == pid]
    sh = [r for r in r3 if r[3] == "bash" and r[0] == parent_of(pid)] if pid > 0 and alive(pid) else []
    return [
        ("sleep 60 & printed the job line [1] PID", m is not None),
        ("the three commands all returned 0", [rc1, rc2, rc3] == [0, 0, 0]),
        ("ps lists bash, sleep and ps", sorted(r[3] for r in r2) == ["bash", "ps", "sleep"]),
        ("ps -AH lists the sleep under its parent shell", bool(sl and sh and sl[0][2] == sh[0][2] + 2)),
    ]


def stop_job_1(session):
    """Silent positioning: stop the background job of an umbrella row, the way the book does (kill %1)."""
    session.run("kill %1")
    wait_until(lambda: pids("sleep") == [], 5)
    session.run("")


def check_003(run):
    m = re.fullmatch(r"\[1\] (\d+)\n", run.out)
    pid = int(m.group(1)) if m else -1
    STATE["sleep"] = pid
    sess = run.session
    ok_bang = pid > 0 and last_pid(sess) == pid
    rc, out, _ = sess.probe("kill -0 $!; echo alive=$?")
    return [
        ("an interactive shell prints the job line [1] PID", m is not None),
        ("$! holds the PID of the sleep", ok_bang),
        ("kill -0 $! succeeds", out.strip().endswith("alive=0")),
        ("it is a sleep 60 process", pid > 0 and open("/proc/%d/cmdline" % pid).read().split("\0")[:2] == ["sleep", "60"]),
        ("it is the only sleep process (none ran before)", pids("sleep") == [pid] and STATE["before"] == []),
    ]


def check_004(run):
    r = ps_rows(run.out)
    sl = [x for x in r if x[3] == "sleep"]
    return [
        ("header PID TTY TIME CMD", ps_header(run.out)),
        ("three lines: bash, sleep and ps", sorted(x[3] for x in r) == ["bash", "ps", "sleep"]),
        ("the sleep PID equals $!", len(sl) == 1 and sl[0][0] == STATE["sleep"] == last_pid(run.session)),
        ("all three share one TTY", len({x[1] for x in r}) == 1 and r[0][1].startswith("pts/")),
    ]


def sleep_under_shell(text):
    """(sleep line indent == its parent's indent + 2, ancestors listed) in a ps -AH output."""
    r = ps_rows(text)
    pid = STATE["sleep"]
    sl = [x for x in r if x[0] == pid]
    par = [x for x in r if x[0] == parent_of(pid)] if alive(pid) else []
    return bool(sl and par and par[0][3] == "bash" and sl[0][2] == par[0][2] + 2), r


def check_005(run):
    ok, r = sleep_under_shell(run.out)
    first = r[0] if r else None
    return [
        ("header PID TTY TIME CMD", ps_header(run.out)),
        ("sleep sits two spaces deeper than the bash that is its parent", ok),
        ("the tree starts with PID 1 at indent 0 (the lab init)", first is not None and first[0] == 1 and first[2] == 0),
        ("other processes of the container appear too", len(r) > 4),
    ]


def check_006(run):
    (c1, rc1, o1, _), (c2, rc2, o2, _) = run.steps
    words = {x[3] for x in ps_rows(o1)}
    ok, r = sleep_under_shell(o2)
    return [
        ("ps names bash, sleep and ps", {"bash", "sleep", "ps"} <= words),
        ("both commands returned 0", [rc1, rc2] == [0, 0]),
        ("in ps -AH the sleep line is indented deeper than bash", ok),
    ]


def check_007(run):
    out = run.out
    ls = lines_of(out)
    hdr = re.fullmatch(r"\s*PID\s+PPID COMMAND", ls[0]) if ls else None
    rows = [l.split() for l in ls[1:]]
    byc = {r[2]: (int(r[0]), int(r[1])) for r in rows if len(r) == 3}
    ok = "bash" in byc and "sleep" in byc and byc["sleep"][1] == byc["bash"][0]
    return [
        ("header PID PPID COMMAND", hdr is not None),
        ("the PPID of sleep equals the PID of bash (the shell is the parent)", ok),
        ("the sleep line is the one started by the row 003 (PID from $!)", "sleep" in byc and byc["sleep"][0] == STATE["sleep"]),
    ]


def check_056(run):
    flush = STATE.get("flush", "")
    notices = run.notices[0] + [l for l in lines_of(flush) if l.startswith("[")]
    return [
        ("kill %1 printed nothing", run.out == ""),
        ("the sleep process is gone within a bounded wait", STATE.get("gone") is True and not alive(STATE["sleep"])),
        ("no sleep process is left", pids("sleep") == []),
        ("the shell reported the job as Terminated (SIGTERM)", any(re.search(r"Terminated\s+sleep 60$", n) for n in notices)),
    ]


def check_008(run):
    r = ps_rows(run.out)
    indents_ok = all(r[i + 1][2] <= r[i][2] + 2 for i in range(len(r) - 1))
    mine = [x for x in r if x[3] == "ps"]
    return [
        ("header PID TTY TIME CMD", ps_header(run.out)),
        ("the tree starts with PID 1 at indent 0", bool(r) and r[0][0] == 1 and r[0][2] == 0),
        ("children are indented by two spaces per level", indents_ok and any(x[2] >= 4 for x in r)),
        ("the shell's ps is one level below the shell", bool(mine) and mine[0][2] >= 2),
    ]


def decoy_pid():
    p = pids("vi-decoy")
    return p[0] if len(p) == 1 else -1


def check_009(run):
    dp = decoy_pid()
    return [
        ("kill printed its usage line (it got no process id)", run.out.startswith("kill: usage: kill")),
        ("the decoy (named vi-decoy) was running before and is still running", dp > 0 and alive(dp)),
        ("the decoy PID is what the lesson started", dp == STATE["decoy"]),
    ]


def check_010(run):
    r = ps_rows(run.out)
    names = [x[3] for x in r]
    return [
        ("header PID TTY TIME CMD", ps_header(run.out)),
        ("PID 1 is listed", any(x[0] == 1 for x in r)),
        ("the decoy and the ps itself are listed", "vi-decoy" in names and "ps" in names),
        ("every line is one process with a PID, TTY, TIME and CMD", len(r) == len(lines_of(run.out)) - 1),
    ]


def check_011(run):
    r = ps_rows(run.out)
    return [
        ("exactly one line, the decoy", len(r) == 1 and r[0][3] == "vi-decoy" and r[0][0] == STATE["decoy"]),
        ("no grep line (ps -A prints command names only, and grep has no vi in it)", "grep" not in run.out),
    ]


def check_012(run):
    return [
        ("the decoy PID has fewer than six digits, so ps pads it with spaces", STATE["decoy"] < 100000),
        ("one line, and it is empty: the second field is not the PID", run.out == "\n"),
        ("the PID is not in the output", str(STATE["decoy"]) not in run.out),
    ]


def start_decoy_pre(session):
    out = runner.lesson("decoy")
    wait_until(lambda: len(pids("vi-decoy")) == 1, 5)
    STATE["decoy"] = decoy_pid()


def stop_decoy(session):
    session.quiet("pkill -x vi-decoy; rm -f vi-decoy")
    wait_until(lambda: pids("vi-decoy") == [], 5)


def block_013(run):
    (c1, rc1, o1, _), (c2, rc2, o2, _), (c3, rc3, o3, _), (c4, rc4, o4, _) = run.steps
    m = re.fullmatch(r"\[1\] (\d+)\n", o1)
    pid = int(m.group(1)) if m else -1
    return [
        ("sleep 61 & printed the job line", m is not None),
        ("the first pgrep printed exactly the PID of the sleep ($!)", o2 == "%d\n" % pid and rc2 == 0),
        ("kill $! printed nothing and returned 0", o3 == "" and rc3 == 0),
        ("the second pgrep printed nothing and returned 1", o4 == "" and rc4 == 1),
        ("the shell reported sleep 61 as Terminated", any(re.search(r"Terminated\s+sleep 61$", n) for n in run.notices[3] + run.notices[2])),
        ("the child is gone", pid > 0 and not alive(pid)),
        ("no other sleep ran before the exercise", STATE["before"] == []),
    ]


def check_014(run):
    m = re.fullmatch(r"\[1\] (\d+)\n", run.out)
    pid = int(m.group(1)) if m else -1
    STATE["s61"] = pid
    return [
        ("the job line [1] PID", m is not None),
        ("$! holds that PID and kill -0 succeeds", pid > 0 and last_pid(run.session) == pid and alive(pid)),
        ("it is a sleep 61", pid > 0 and open("/proc/%d/cmdline" % pid).read().split("\0")[:2] == ["sleep", "61"]),
        ("it is the only sleep process", pids("sleep") == [pid]),
    ]


def check_015(run):
    return [("pgrep printed one integer, the PID in $!", run.out == "%d\n" % STATE["s61"] == "%d\n" % last_pid(run.session))]


def check_016(run):
    pid = STATE["s61"]
    notes = run.notices[0] + [l for l in lines_of(STATE.get("flush", "")) if l.startswith("[")]
    return [
        ("kill printed nothing", run.out == ""),
        ("the sleep process is gone within a bounded wait", STATE.get("gone") is True and not alive(pid)),
        ("kill -0 on the old PID fails", not os.path.exists("/proc/%d" % pid)),
        ("the shell later printed [1]+ Terminated sleep 61 (SIGTERM, kill's default)", any(re.search(r"Terminated\s+sleep 61$", n) for n in notes)),
    ]


def check_018(run):
    (c1, rc1, o1, _), (c2, rc2, o2, _), (c3, rc3, o3, _), (c4, rc4, o4, _) = run.steps
    pid = int(re.fullmatch(r"\[1\] (\d+)\n", o1).group(1))
    return [
        ("the first pgrep printed the same number as $!", o2 == "%d\n" % pid and rc2 == 0),
        ("the second pgrep printed nothing (status 1)", o4 == "" and rc4 == 1),
        ("a process list no longer holds that PID", not os.path.exists("/proc/%d" % pid) and str(pid) not in runner.as_learner(["ps", "-A"]).stdout),
    ]


def check_019(run):
    (c1, rc1, o1, _), (c2, rc2, o2, _), (c3, rc3, o3, _), (c4, rc4, o4, _) = run.steps
    pid = int(re.fullmatch(r"\[1\] (\d+)\n", o1).group(1))
    return [
        ("pgrep printed exactly one PID, the sleep 62, before it was given to kill", o2 == "%d\n" % pid and rc2 == 0),
        ("kill $(pgrep -x sleep) returned 0 and printed nothing", rc3 == 0 and o3 == ""),
        ("afterwards pgrep printed nothing (status 1)", o4 == "" and rc4 == 1),
        ("the sleep 62 is gone", not os.path.exists("/proc/%d" % pid)),
    ]


PROCESS = {
    "name": "process", "session": "tty",
    "rows": [
        T("C-Step08-001", st=0, fn=check_001, diag=""),
        T("C-Step08-002", steps=["sleep 60 &", "ps", "ps -AH"], fn=umbrella_002, post=stop_job_1, rc_of=0),
        T("C-Step08-003", fn=check_003, pre=note_sleeps),
        T("C-Step08-004", fn=check_004),
        T("C-Step08-005", fn=check_005),
        T("C-Step08-006", steps=["ps", "ps -AH"], fn=check_006, rc_of=0),
        T("C-Step08-007", cmd="ps -o pid,ppid,comm", fn=check_007),
        T("C-Step08-056", cmd="kill %1", steps=[("kill %1", kill_and_flush)], fn=check_056),
        T("C-Step08-008", fn=check_008),
        T("C-Step08-009", pre=start_decoy_pre, cmd=None, fn=check_009, st=2),
        T("C-Step08-010", cmd="ps -A", fn=check_010),
        T("C-Step08-011", cmd="ps -A | grep vi", fn=check_011),
        T("C-Step08-012", cmd='ps -A | grep vi | cut -f2 -d" "', fn=check_012, book=False, post=stop_decoy),
        T("C-Step08-013", steps=["sleep 61 &", "pgrep -x sleep", ("kill $!", settle_sleep), "pgrep -x sleep"],
          fn=block_013, pre=note_sleeps, rc_of=2),
        T("C-Step08-014", cmd="sleep 61 &", fn=check_014),
        T("C-Step08-015", cmd="pgrep -x sleep", fn=check_015),
        T("C-Step08-016", steps=[("kill $!", kill_and_flush)], fn=check_016),
        T("C-Step08-017", cmd="pgrep -x sleep", st=1, out="", diag="pgrep: no process is named sleep (empty output, status 1)"),
        T("C-Step08-018", steps=["sleep 61 &", "pgrep -x sleep", ("kill $!", settle_sleep), "pgrep -x sleep"],
          fn=check_018, rc_of=1),
        T("C-Step08-019", steps=["sleep 62 &", "pgrep -x sleep", ("kill $(pgrep -x sleep)", settle_sleep), "pgrep -x sleep"],
          fn=check_019, rc_of=2),
    ],
}

SCENARIOS = [PROCESS]
