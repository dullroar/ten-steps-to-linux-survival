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
import time

import runner
from runner import R, T, S, K, SCREEN_PROMPT, pids, alive, wait_until, lines_of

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

# ------------------------------------------------------------------ scenario: top on a terminal (rows 020-022)

def top_screen(t, res):
    """Start the printed `top` and check its first screen. Returns the screen text."""
    t.type("top")
    s = t.wait(r"PID USER", 10)
    res.check(re.search(r"^top - \d\d:\d\d:\d\d up ", s, re.M) is not None, "the first line is the top - summary")
    res.check(re.search(r"^Tasks: +\d+ total", s, re.M) is not None, "a Tasks: line")
    res.check(re.search(r"^%Cpu\(s\):", s, re.M) is not None, "a %Cpu(s) line")
    res.check(re.search(r"^\s*PID USER +PR +NI +VIRT +RES +SHR S +%CPU +%MEM +TIME\+ +COMMAND", s, re.M) is not None, "the PID USER table header")
    res.check(re.search(r"^\s*\d+ learner .* top\s*$", s, re.M) is not None, "the table lists the learner's own top process")
    return s


def clock(t):
    m = re.search(r"^top - (\d\d:\d\d:\d\d)", t.text(), re.M)
    return m.group(1) if m else None


def top_leave(t, res, key, why):
    """After the key: the prompt returns, the clock stops and no top process is left."""
    t.wait(SCREEN_PROMPT, 8)
    res.check(wait_until(lambda: pids("top") == [], 5), "no top process is left after " + why)


def row_020(t, res):
    s = top_screen(t, res)
    c0 = clock(t)
    t0 = time.time()
    changed = wait_until(lambda: clock(t) != c0, 8, 0.1)
    res.check(changed, "the clock in the top - line changes by itself (the screen redraws)")
    res.check(time.time() - t0 < 6, "the redraw comes within the default 3 second delay (took %.1f s)" % (time.time() - t0))
    t.key("q")
    t.wait(SCREEN_PROMPT, 8)
    return 0


def row_021(t, res):
    top_screen(t, res)
    t.key("Q")
    time.sleep(2.0)
    res.check(len(pids("top")) == 1, "a capital Q does not quit top (the book's Note was edited to say so)")
    res.check(re.search(SCREEN_PROMPT, t.text(), re.M) is None, "no prompt is back after the capital Q")
    t.key("q")
    top_leave(t, res, "q", "q")
    st = t.status()
    res.check(st == 0, "top exits with status 0 after q (got %s)" % st)
    return st


def row_022(t, res):
    top_screen(t, res)
    t.key("C-c")
    t.wait(SCREEN_PROMPT, 8)
    res.check(wait_until(lambda: pids("top") == [], 5), "no top process is left after Ctrl-C")
    seen = t.text()
    time.sleep(3.5)
    res.check(t.text() == seen, "the screen no longer redraws once the prompt is back")
    return "n/a"


TOP = {
    "name": "top", "session": None,
    "rows": [
        K("C-Step08-020", row_020, cmd="top"),
        K("C-Step08-021", row_021, cmd="top"),
        K("C-Step08-022", row_022, cmd="top"),
    ],
}

# ------------------------------------------------------------------ scenario: top -b (rows 023-026)

def top_batch(run):
    out = run.out
    ls = lines_of(out)
    m = re.search(r"^Tasks:\s+(\d+) total", out, re.M)
    hdr = [i for i, l in enumerate(ls) if re.match(r"\s*PID USER +PR +NI +VIRT +RES +SHR S +%CPU +%MEM +TIME\+ +COMMAND", l)]
    h = hdr[0] if hdr else -1
    procs = [l for l in ls[h + 1:] if l.strip()] if h >= 0 else []
    total = int(m.group(1)) if m else -1
    return [
        ("the first line is the top - summary", bool(ls) and re.match(r"top - \d\d:\d\d:\d\d up ", ls[0]) is not None),
        ("the second line is Tasks:", len(ls) > 1 and ls[1].startswith("Tasks:")),
        ("a %Cpu(s) line follows", any(l.startswith("%Cpu(s)") for l in ls[:5])),
        ("the table starts with the PID USER header", h >= 5),
        ("head -15 cut it to at most 15 lines, one process row per task up to that limit",
         len(ls) <= 15 and len(procs) == min(15 - h - 1, total)),
        ("the pipeline status is head's (0)", run.rc == 0),
    ]


def top_mem_sorted(run):
    ls = lines_of(run.out)
    hdr = [i for i, l in enumerate(ls) if re.match(r"\s*PID USER", l)]
    h = hdr[0] if hdr else -1
    rows = [l.split() for l in ls[h + 1:] if l.strip()]
    mem = [float(r[9]) for r in rows]
    hog = pids("memhog-marker", exact=False)
    first = rows[0] if rows else []
    return top_batch(run) + [
        ("the %MEM column is sorted largest first", mem == sorted(mem, reverse=True)),
        ("the first row is the 300 MB python3 child that the lesson started (not the PID order or the CPU order)",
         len(hog) == 1 and bool(first) and int(first[0]) == hog[0] and first[-1] == "python3" and mem[0] >= 0.5),
    ]


TOPB = {
    "name": "top-batch", "session": "pipe",
    "rows": [
        R("C-Step08-023", cmd="top -b -n 1 | head -15", fn=top_batch),
        R("C-Step08-024", fn=top_batch),
        R("C-Step08-025", cmd="top -b -n 1 | head -15", fn=top_batch),
        R("C-Step08-026", cmd="top -b -n 1 -o %MEM | head -15", lesson="memhog", fn=top_mem_sorted, unprinted=("top -b -n 1 -o %MEM | head -15",),
          post="pkill -f memhog-marker; true"),
    ],
}


# ------------------------------------------------------------------ scenario: /proc as the learner

def sh_pid(run):
    return int(run.session.probe("echo $$")[1].strip())


def numeric_listing(out):
    return [l for l in lines_of(out) if l.isdigit()]


def row_027(run):
    names = lines_of(run.out)
    me = sh_pid(run)
    return [
        ("PID 1 and the shell's PID are listed", "1" in names and str(me) in names),
        ("names of system-wide files: cpuinfo, meminfo, self, uptime, version", {"cpuinfo", "meminfo", "self", "uptime", "version"} <= set(names)),
        ("the numeric entries are the container's processes (the shell is one of them)", len(numeric_listing(run.out)) >= 3),
    ]


LS_L = re.compile(r"^([-dlcbps][rwxsStT-]{9})\s+\d+ (\S+)\s+(\S+)\s+\d+ \w{3} +\d+ [\d:]{4,5} (\S+)( -> .*)?$")


def row_028(run):
    ls = lines_of(run.out)
    ents = {}
    for l in ls[1:]:
        m = LS_L.match(l)
        if m:
            ents[m.group(4)] = m.groups()
    me = str(sh_pid(run))
    nums = {k: v for k, v in ents.items() if k.isdigit()}
    return [
        ("the first line is total 0", ls[0] == "total 0"),
        ("every numeric entry is a directory dr-xr-xr-x", bool(nums) and all(v[0] == "dr-xr-xr-x" for v in nums.values())),
        ("PID 1 belongs to root", nums.get("1", ("", "", ""))[1] == "root"),
        ("the learner's own shell directory belongs to learner", nums.get(me, ("", "", ""))[1] == "learner"),
        ("every line after total is an ls -l entry (file type letter, nine permission characters)",
         all(re.match(r"^[-dlcbps][rwxsStT-]{9} ", l) for l in ls[1:])),
    ]


def block_031(run):
    o = run.outs()
    me = sh_pid(run)
    return [
        ("ls /proc | head: 10 names, the first is 1", lines_of(o[0])[0] == "1" and len(lines_of(o[0])) == 10),
        ("ls -ld names the shell's folder, owned by learner", re.fullmatch(r"dr-xr-xr-x \d+ learner learner \d+ \w{3} +\d+ [\d:]{4,5} /proc/%d\n" % me, o[1]) is not None),
        ("ls /proc/$$ | head -20: 20 names with cmdline", len(lines_of(o[2])) == 20 and "cmdline" in lines_of(o[2])),
        ("grep Name prints Name: bash", o[3] == "Name:\tbash\n"),
        ("cat io lists rchar and wchar", o[4].startswith("rchar: ") and "\nwchar: " in o[4]),
        ("all five returned 0", run.rcs() == [0] * 5),
    ]


def row_032(run):
    ls = lines_of(run.out)
    return [("10 names, the first is 1 (numeric names sort before the others)", len(ls) == 10 and ls[0] == "1"),
            ("each line is a PID or a name of a file in /proc", all(re.fullmatch(r"\w[\w.-]*", l) for l in ls))]


def row_033(run):
    me = sh_pid(run)
    return [("one line: dr-xr-xr-x, owner learner, ending in /proc/<shell pid>",
             re.fullmatch(r"dr-xr-xr-x \d+ learner learner \d+ \w{3} +\d+ [\d:]{4,5} /proc/%d\n" % me, run.out) is not None)]


def row_034(run):
    ls = lines_of(run.out)
    return [("exactly 20 names", len(ls) == 20),
            ("they include cmdline, comm, cwd and environ", {"cmdline", "comm", "cwd", "environ"} <= set(ls)),
            ("status is NOT among the first 20 names (the book's Check now says it comes further down)", "status" not in ls)]


IO_NAMES = ["rchar", "wchar", "syscr", "syscw", "read_bytes", "write_bytes", "cancelled_write_bytes"]


def io_ok(text):
    ls = lines_of(text)
    return len(ls) == 7 and all(re.fullmatch(r"%s: \d+" % n, l) for n, l in zip(IO_NAMES, ls))


def row_036(run):
    return [("seven lines rchar: ... cancelled_write_bytes: in order, each with a number", io_ok(run.out))]


def check_037(run):
    o = run.outs()
    me = sh_pid(run)
    return [
        ("ls /proc shows numeric folders", len(numeric_listing(o[0])) >= 3),
        ("ls -ld shows the shell's folder owned by learner", re.search(r" learner learner .* /proc/%d\n" % me, o[1]) is not None),
        ("the full ls /proc/$$ holds cmdline and status", {"cmdline", "status"} <= set(lines_of(o[2]))),
        ("status names bash", o[3] == "Name:\tbash\n"),
        ("io lists rchar and wchar", "rchar: " in o[4] and "wchar: " in o[4]),
        ("all five returned 0", run.rcs() == [0] * 5),
    ]


def row_038(run):
    o = run.outs()
    a, b = o[0], o[2]
    val = lambda t, k: int(re.search(r"^%s: (\d+)$" % k, t, re.M).group(1))
    return [
        ("two outputs of seven lines each", io_ok(a) and io_ok(b)),
        ("rchar grew", val(b, "rchar") > val(a, "rchar")),
        ("syscr grew", val(b, "syscr") > val(a, "syscr")),
        ("all three commands returned 0", run.rcs() == [0, 0, 0]),
    ]


def nproc_of(run):
    return int(run.session.probe("nproc")[1].strip())


def row_039(run):
    out = run.out
    n = nproc_of(run)
    blocks = [b for b in out.split("\n\n") if b.strip()]
    arch = run.session.probe("uname -m")[1].strip()
    return [
        ("one block per CPU, as many as nproc says", len(blocks) == n),
        ("the first line is processor<TAB>: 0", out.startswith("processor\t: 0\n")),
        ("each block has vendor_id/cpu family or the arm64 equivalents, cpu MHz or BogoMIPS", all(("vendor_id" in b or "CPU implementer" in b) for b in blocks)),
        ("x86-64: a model name line and flags per CPU", arch != "x86_64" or (out.count("model name\t: ") == n and out.count("\nflags\t\t: ") == n)),
    ]


def row_041(run):
    n = nproc_of(run)
    return [("one positive integer", re.fullmatch(r"[1-9]\d*\n", run.out) is not None),
            ("it equals nproc", run.out == "%d\n" % n)]


def check_042(run):
    o = run.outs()
    return [("the two numbers are equal", o[0] == o[1] and re.fullmatch(r"[1-9]\d*\n", o[0]) is not None),
            ("both commands returned 0", run.rcs() == [0, 0])]


def row_043(run):
    n = nproc_of(run)
    ls = lines_of(run.out)
    return [("one model name line for each processor", len(ls) == n),
            ("each line is model name<TAB>: and a CPU name", all(re.fullmatch(r"model name\t: \S.*", l) for l in ls))]


PROC = {
    "name": "proc", "session": "pipe",
    "rows": [
        R("C-Step08-027", fn=row_027),
        R("C-Step08-028", fn=row_028),
        R("C-Step08-031", steps=["ls /proc | head", "ls -ld /proc/$$", "ls /proc/$$ | head -20", "grep Name /proc/$$/status", "cat /proc/$$/io"], fn=block_031, rc_of=0),
        R("C-Step08-032", fn=row_032),
        R("C-Step08-033", fn=row_033),
        R("C-Step08-034", fn=row_034),
        R("C-Step08-035", out="Name:\tbash\n"),
        R("C-Step08-036", fn=row_036),
        R("C-Step08-037", steps=["ls /proc", "ls -ld /proc/$$", "ls /proc/$$", "grep Name /proc/$$/status", "cat /proc/$$/io"], fn=check_037, rc_of=0),
        R("C-Step08-038", steps=["cat /proc/$$/io", "ls > /dev/null", "cat /proc/$$/io"], unprinted=("ls > /dev/null",), fn=row_038, rc_of=2),
        R("C-Step08-039", fn=row_039),
        R("C-Step08-040", cmd="grep -c '^processor' /proc/cpuinfo", fn=row_041),
        R("C-Step08-041", fn=row_041),
        R("C-Step08-042", steps=["grep -c '^processor' /proc/cpuinfo", "nproc"], fn=check_042, rc_of=0),
        R("C-Step08-043", cmd="grep 'model name' /proc/cpuinfo", fn=row_043),
    ],
}


# ------------------------------------------------------------------ scenario: /proc of PID 1 as root

def row_029(run):
    ls = lines_of(run.out)
    names = {}
    for l in ls[1:]:
        m = LS_L.match(l)
        if m:
            names[m.group(4)] = m.group(5) or ""
    want = ["attr", "auxv", "cgroup", "clear_refs", "cmdline", "comm", "coredump_filter", "cpuset", "cwd", "environ", "exe", "fd",
            "fdinfo", "gid_map", "io", "limits", "loginuid", "map_files", "maps", "mem"]
    return [
        ("the listing starts with total 0", ls[0] == "total 0"),
        ("every name of the book's list is there (autogroup is a kernel option the container host lacks)", all(n in names for n in want)),
        ("cwd and exe are readable links (root reads PID 1): exe points to the init", names.get("exe", "").endswith("/docker-init") and names.get("cwd", "").startswith(" -> /")),
        ("every line parsed as ls -l output", len(names) == len(ls) - 1),
    ]


def row_030(run):
    return [("seven lines in the book's order, each followed by a number", io_ok(run.out))]


ROOT = {
    "name": "proc-root", "session": "root",
    "rows": [
        S("C-Step08-029", fn=row_029),
        S("C-Step08-030", fn=row_030),
    ],
}


# ------------------------------------------------------------------ scenario: logs

LOGS_REQ = {"alternatives.log", "apt", "dpkg.log", "dmesg", "syslog"}
EXT4 = "[   15.828463] EXT4-fs (dm-1): re-mounted. Opts: errors=remount-ro"
FOUR = ["boot ok", "EXT4-fs: errors=remount-ro", "disk Error 7", "all fine"]


def row_044(run):
    names = set(lines_of(run.out))
    return [("the listing holds alternatives.log, apt, dpkg.log and the seeded dmesg and syslog", LOGS_REQ <= names)]


def row_045(run):
    return [("no kernel log reaches stdout", run.out == ""),
            ("dmesg is refused with the book's new sentence's words", run.err == "dmesg: read kernel buffer failed: Operation not permitted\n")]


LOGS = {
    "name": "logs", "session": "pipe",
    "rows": [
        R("C-Step08-044", fn=row_044),
        R("C-Step08-045", cmd="dmesg", st=1, out="", err="dmesg: read kernel buffer failed: Operation not permitted\n", book=True),
        R("C-Step08-046", out=EXT4 + "\n", probes=[("grep -ci error /var/log/dmesg", "1\n"), ("stat -c %a /var/log/dmesg", "644\n")]),
        R("C-Step08-047", steps=["mkdir logs",
                                 "printf '%s\\n' 'boot ok' 'EXT4-fs: errors=remount-ro' 'disk Error 7' 'all fine' > logs/dmesg",
                                 "ls logs", "grep -i error logs/dmesg"],
          fn=lambda run: [("the four commands returned 0 and printed what the book says",
                           run.rcs() == [0, 0, 0, 0] and run.outs() == ["", "", "dmesg\n", "EXT4-fs: errors=remount-ro\ndisk Error 7\n"])],
          rc_of=0, post="rm -rf logs"),
        R("C-Step08-048", out="", probes=[("test -d logs && echo dir", "dir\n")]),
        R("C-Step08-049", out="", probes=[("cat logs/dmesg", "\n".join(FOUR) + "\n")]),
        R("C-Step08-050", out="dmesg\n"),
        R("C-Step08-051", out="EXT4-fs: errors=remount-ro\ndisk Error 7\n"),
        R("C-Step08-052", steps=["ls logs", "grep -i error logs/dmesg"],
          fn=lambda run: [("ls prints dmesg", run.outs()[0] == "dmesg\n"),
                          ("grep -i prints only the two error lines, whatever the case",
                           run.outs()[1] == "EXT4-fs: errors=remount-ro\ndisk Error 7\n" and "boot ok" not in run.outs()[1] and "all fine" not in run.outs()[1])],
          rc_of=1),
        R("C-Step08-053", out="2\n"),
    ],
}

# ------------------------------------------------------------------ scenario: man pages, info and apropos (Step09)

MAN_STATUS = r"^ ?Manual page ls\(1\) line (\d+)(?:/\d+ +\d+%)? \(press h for help or q to quit\)"


def man_ls_screen(t, res):
    t.type("man ls")
    s = t.wait(MAN_STATUS, 10)
    ls = s.split("\n")
    res.check(re.fullmatch(r"LS\(1\) +User Commands +LS\(1\)", ls[0]) is not None, "the first line is LS(1) User Commands LS(1)")
    res.check(re.search(r"^NAME\n +ls - list directory contents$", s, re.M) is not None, "the NAME section says ls - list directory contents")
    res.check(ls[-1].strip().startswith("Manual page ls(1) line 1 (press h for help or q to quit)"),
              "the last screen line is Manual page ls(1) line 1 (press h for help or q to quit)")
    return s


def line_no(t):
    m = re.search(MAN_STATUS, t.text(), re.M)
    return int(m.group(1)) if m else None


def row_man_001(t, res):
    man_ls_screen(t, res)
    t.key("q")
    t.wait(SCREEN_PROMPT, 8)
    st = t.status()
    res.check(st == 0, "man exits with status 0 after q (got %s)" % st)
    res.check(pids("man") == [] and pids("less") == [], "no man or less process is left")
    return st


def row_man_003(t, res):
    man_ls_screen(t, res)
    t.key("Space")
    wait_until(lambda: (line_no(t) or 1) > 1, 5)
    n1 = line_no(t)
    res.check(n1 is not None and n1 > 1, "after Space the status line shows a line number above 1 (got %s)" % n1)
    # every --all of the page is above this screen, so a search forward finds nothing
    t.type("/--all")
    t.wait(r"Pattern not found", 5)
    res.check(True, "searching forward past the last --all says Pattern not found")
    t.key("Enter")
    wait_until(lambda: line_no(t) is not None, 5)
    t.key("g")
    wait_until(lambda: line_no(t) == 1, 5)
    res.check(line_no(t) == 1, "g jumps back to line 1")
    t.type("/--all")
    wait_until(lambda: (line_no(t) or 1) > 1, 5)
    s = t.text()
    n2 = line_no(t)
    res.check(n2 is not None and n2 > 1, "the search scrolled the page (status line %s)" % n2)
    res.check(s.split("\n")[0].strip() == "-a, --all", "the first screen line is the -a, --all line (got %r)" % s.split("\n")[0])
    t.key("Q")
    t.wait(SCREEN_PROMPT, 8)
    st = t.status()
    res.check(st == 0, "man exits with status 0 after Q (got %s)" % st)
    res.check(pids("man") == [] and pids("less") == [], "no man or less process is left")
    return st


def info_screen(t, res, name, row0, heading, status_re):
    t.type("info " + name)
    s = t.wait(status_re, 10)
    ls = s.split("\n")
    res.check(ls[0].startswith(row0), "the first screen line is %r (got %r)" % (row0, ls[0]))
    res.check(heading in s, "the node text shows %r" % heading)
    return s


def info_quit(t, res, name):
    t.key("q")
    t.wait(SCREEN_PROMPT, 8)
    st = t.status()
    res.check(st == 0, "info exits with status 0 after q (got %s)" % st)
    res.check(pids("info") == [], "no info process is left")
    res.check(re.search(r"^-----Info: ", t.text(), re.M) is None, "the info screen is gone")
    return st


FIND_STATUS = r"^-----Info: \(find\)Invoking find, \d+ lines --Top"


def row_info_017(t, res):
    s = info_screen(t, res, "find", "Next: Invoking locate,  Up: Reference", "8.1 Invoking \u2018find\u2019", FIND_STATUS)
    res.check("find [-H] [-L] [-P] [-D DEBUGOPTIONS] [-OLEVEL] [FILE...] [EXPRESSION]" in s, "the node text has find's synopsis")
    return info_quit(t, res, "find")


def row_info_019(t, res):
    info_screen(t, res, "find", "Next: Invoking locate,  Up: Reference", "8.1 Invoking \u2018find\u2019", FIND_STATUS)
    t.key("q")
    t.wait(SCREEN_PROMPT, 8)
    res.check(wait_until(lambda: pids("info") == [], 5), "no info process remains after q")
    st = t.status()
    res.check(st == 0, "the shell prompt is back and info exited with status 0 (got %s)" % st)
    return st


def row_info_036(t, res):
    info_screen(t, res, "info", "Next: Stand-alone Info,  Up: (dir)", "Stand-alone GNU Info", r"^-----Info: \(info-stnd\)Top")
    return info_quit(t, res, "info")


def first_line(rx, what):
    return lambda run: [(what, re.fullmatch(rx + r"\n", run.out) is not None)]


def m_004(run):
    return [("one line: MAN(1) Manual pager utils MAN(1)", re.fullmatch(r"MAN\(1\) +Manual pager utils +MAN\(1\)\n", run.out) is not None)]


def m_005(run):
    return [("no output (stdout is a file, so no pager)", run.out == ""),
            ("ls.txt is not empty and its first line starts LS(1)", True)]


def m_006(run):
    ls = lines_of(run.out)
    return [("the line that describes -l: leading spaces, -l and the words use a long listing format",
             any(re.fullmatch(r" +-l +use a long listing format", l) for l in ls))]


def m_007(run):
    ls = lines_of(run.out)
    return [("the -a, --all line with its text on the next line", any(re.fullmatch(r" +-a, --all", l) for l in ls)),
            ("the text is do not ignore entries starting with .", "do not ignore entries starting with ." in run.session.probe("grep -A1 -e '^ *-a, --all' ls.txt")[1])]


def m_011(run):
    return [("one line starting PASSWD(5) with File Formats", re.fullmatch(r"PASSWD\(5\) +File Formats.* +PASSWD\(5\)\n", run.out) is not None)]


def m_014(run):
    return [("one line starting PASSWD(5)", re.fullmatch(r"PASSWD\(5\) .* PASSWD\(5\)\n", run.out) is not None),
            ("it differs from the section 1 line of the row before", run.out != STATE.get("passwd1"))]


def m_013(run):
    STATE["passwd1"] = run.out
    return [("one line starting PASSWD(1)", re.fullmatch(r"PASSWD\(1\) +User Commands +PASSWD\(1\)\n", run.out) is not None)]


def m_015(run):
    o = run.outs()
    return [("the first starts CRONTAB(1)", re.fullmatch(r"CRONTAB\(1\) .*CRONTAB\(1\)\n", o[0]) is not None),
            ("the second starts CRONTAB(5)", re.fullmatch(r"CRONTAB\(5\) .*CRONTAB\(5\)\n", o[1]) is not None),
            ("the two pages are different", o[0] != o[1])]


def m_016(run):
    ls = lines_of(run.out)
    return [("a line passwd (1) - change user password", "passwd (1)           - change user password" in ls),
            ("a line passwd (5) - the password file", "passwd (5)           - the password file" in ls),
            ("every line has the form name (section) - description", all(re.fullmatch(r"\S+ \(\w+\)\s+- .+", l) for l in ls))]


def m_020(run):
    ls = lines_of(run.out)
    return [("20 lines", len(ls) == 20),
            ("line 1 is File: find.info with Node: Invoking find", ls[0].startswith("File: find.info,  Node: Invoking find,")),
            ("the node text names find", any("find" in l and "searches the directory tree" in l for l in ls))]


def m_021(run):
    ls = lines_of(run.out)
    return [("20 lines", len(ls) == 20),
            ("line 1 starts File: coreutils.info and holds Node: Top", ls[0].startswith("File: coreutils.info,  Node: Top,")),
            ("the text is the Top node of GNU Coreutils", any("GNU Coreutils" in l for l in ls))]


APRO = r"\S+ \(\w+\) +- .+"


def m_022(run):
    ls = lines_of(run.out)
    return [("more than ten lines of the form name (N) - description", len(ls) > 10 and all(re.fullmatch(APRO, l) for l in ls)),
            ("the ed page is listed: ed (1) - line-oriented text editor", "ed (1)               - line-oriented text editor" in ls),
            ("every description or name contains edit (any case)", all(re.search("edit", l, re.I) for l in ls))]


def m_023(run):
    ls = lines_of(run.out)
    return [("a non-empty list in which every line has (8) after the name", bool(ls) and all(re.match(r"\S+ \(8\) ", l) for l in ls)),
            ("vipw (8) and vigr (8) are in it", any(l.startswith("vipw (8)") for l in ls) and any(l.startswith("vigr (8)") for l in ls))]


def m_024(run):
    return [("no output", run.out == "")]


def m_025(run):
    n = int(run.out)
    cnt = int(run.session.probe("awk '/\\(1\\)/{n++} END{print n+0}' edit.txt")[1])
    return [("a positive integer: the number of section 1 lines", n > 0 and n == cnt)]


def m_026(run):
    ls = lines_of(run.out)
    return [("a non-empty list, every line has (8) after the name", bool(ls) and all(re.match(r"\S+ \(8\) ", l) for l in ls)),
            ("it is exactly the (8) lines of the file", ls == lines_of(run.session.probe("grep -F '(8)' edit.txt")[1]))]


def m_027(run):
    ls = lines_of(run.out)
    return [("a non-empty list, every line has (5) after the name", bool(ls) and all(re.match(r"\S+ \(5\) ", l) for l in ls)),
            ("editorconfig-format (5) is in it (the lab's editorconfig package)", any(l.startswith("editorconfig-format (5)") for l in ls))]


def m_029(run):
    rc, out, err = run.session.probe("apropos edit")
    return [("man -k edit prints the same list as apropos edit", rc == 0 and out == run.out and len(lines_of(out)) > 10),
            ("it includes ed (1)", "ed (1)               - line-oriented text editor" in lines_of(run.out))]


def m_030(run):
    ls = lines_of(run.out)
    i = [k for k, l in enumerate(ls) if l.strip() == "-R, -r, --recursive"]
    return [("the line -R, -r, --recursive is there", len(i) == 1),
            ("it is followed by copy directories recursively", bool(i) and ls[i[0] + 1].strip() == "copy directories recursively"),
            ("the earlier line copy contents of special files when recursive is there", any(l.strip() == "copy contents of special files when recursive" for l in ls))]


def m_031(run):
    return [("no output", run.out == "")]


def m_032(run):
    return [("the -R, -r, --recursive line is in the output", any(l.strip() == "-R, -r, --recursive" for l in lines_of(run.out)))]


def m_033(run):
    ls = [l.strip() for l in lines_of(run.out)]
    return [("the -p line that keeps attributes", "-p     same as --preserve=mode,ownership,timestamps" in ls),
            ("the --preserve option line", "--preserve[=ATTR_LIST]" in ls)]


def m_035(run):
    return [("one line starting INFO(1)", re.fullmatch(r"INFO\(1\) +User Commands +INFO\(1\)\n", run.out) is not None)]


def m_037(run):
    return [("stdout is empty", run.out == ""),
            ("stderr is info: No menu item 'man' in node '(dir)Top'", run.err == "info: No menu item 'man' in node '(dir)Top'\n")]


def m_028(run):
    out = run.out
    rc, aout, aerr = run.session.probe("apropos edit")
    lrc = runner.as_learner(["apropos", "edit"])
    return [
        ("Processing manual pages under /usr/share/man... is printed", "Processing manual pages under /usr/share/man..." in out),
        ("the summary counts are printed (manual pages were added, old entries purged)", re.search(r"^\d+ manual pages were added\.$", out, re.M) is not None and re.search(r"^\d+ old database entries were purged\.$", out, re.M) is not None),
        ("apropos edit, as the learner, still lists ed (1) afterwards", lrc.returncode == 0 and "ed (1)               - line-oriented text editor" in lrc.stdout),
        ("mandb printed nothing on stderr", run.err == ""),
    ]


MAN = {
    "name": "man", "session": "pipe",
    "rows": [
        K("C-Step09-001", row_man_001, cmd="man ls"),
        K("C-Step09-003", row_man_003, cmd="man ls"),
        R("C-Step09-004", cmd="man man | head -n 1", fn=m_004, book=False),
        R("C-Step09-005", cmd="man ls > ls.txt", fn=m_005,
          probes=[("head -n 1 ls.txt | cut -c1-5", "LS(1)\n"), ("test -s ls.txt && echo notempty", "notempty\n")]),
        R("C-Step09-006", cmd='grep -e "^ *-l" ls.txt', fn=m_006),
        R("C-Step09-007", cmd='grep -e "^ *-a" ls.txt', fn=m_007, book=False),
        R("C-Step09-008", cmd="man ifconfig | head -n 1", re=r"IFCONFIG\(8\) +Linux System Administrator's Manual +IFCONFIG\(8\)\n", book=False),
        R("C-Step09-009", cmd="man passwd | head -n 1", book=False, re=r"PASSWD\(1\) +User Commands +PASSWD\(1\)\n"),
        R("C-Step09-011", cmd="man 5 passwd | head -n 1", fn=m_011),
        R("C-Step09-013", cmd="man 1 passwd | head -n 1", fn=m_013, unprinted=("man 1 passwd | head -n 1",)),
        R("C-Step09-014", cmd="man 5 passwd | head -n 1", fn=m_014),
        R("C-Step09-015", steps=["man 1 crontab | head -n 1", "man 5 crontab | head -n 1"], unprinted=("man 1 crontab | head -n 1", "man 5 crontab | head -n 1"), fn=m_015, rc_of=0),
        R("C-Step09-016", cmd="man -k passwd", fn=m_016),
        K("C-Step09-017", row_info_017, cmd="info find"),
        K("C-Step09-019", row_info_019, cmd="info find"),
        R("C-Step09-020", cmd="info --output=- find | head -n 20", fn=m_020),
        R("C-Step09-021", cmd="info --output=- coreutils | head -n 20", fn=m_021, unprinted=("info --output=- coreutils | head -n 20",)),
        R("C-Step09-022", fn=m_022),
        R("C-Step09-023", fn=m_023),
        R("C-Step09-024", cmd="apropos edit > edit.txt", fn=m_024,
          probes=[("test -s edit.txt && echo notempty", "notempty\n"), ("grep -c 'nothing appropriate' edit.txt; true", "0\n")]),
        R("C-Step09-025", cmd='grep -c "(1)" edit.txt', fn=m_025),
        R("C-Step09-026", cmd='grep "(8)" edit.txt', fn=m_026),
        R("C-Step09-027", cmd='grep "(5)" edit.txt', fn=m_027, unprinted=('grep "(5)" edit.txt',)),
        R("C-Step09-029", cmd="man -k edit", fn=m_029),
        R("C-Step09-030", fn=m_030),
        R("C-Step09-031", cmd="man cp > cp.txt", fn=m_031, probes=[("head -n 1 cp.txt | cut -c1-5", "CP(1)\n")]),
        R("C-Step09-032", cmd='grep -i "recurs" cp.txt', fn=m_032),
        R("C-Step09-033", cmd='grep -i "preserv" cp.txt', fn=m_033, unprinted=('grep -i "preserv" cp.txt',)),
        R("C-Step09-034", cmd="man man | head -n 1", fn=m_004, book=False),
        R("C-Step09-035", cmd="man info | head -n 1", fn=m_035, book=False),
        K("C-Step09-036", row_info_036, cmd="info info"),
        R("C-Step09-037", cmd="info man", st=1, out="", err="info: No menu item 'man' in node '(dir)Top'\n"),
    ],
}

MANDB = {
    "name": "mandb", "session": "root",
    "rows": [S("C-Step09-028", cmd="mandb", fn=m_028)],
}

SCENARIOS = [PROCESS, TOP, TOPB, PROC, ROOT, LOGS, MAN, MANDB]
