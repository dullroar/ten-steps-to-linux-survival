"""Signals and exit statuses (Step10.md, rows 057-102). One persistent shell: `$!`, `$?` and
the background sleep carry from row to row as at the reader's prompt."""
from engine import R, Scenario

DEAD = '[ -z "$(ps -o stat= -p $! | grep -v ^Z)" ]'   # killed: gone, or a zombie that is not running any more
WAIT137 = "wait $!; [ $? -eq 137 ]"


def sig_rows(first, form, cmd_kill):
    return []


signals = Scenario("admin/signals", "signals", [
    R("C-Step10-057", "kill -s 9 $!", pre=["sleep 60 &"], pre_sh=["kill -0 $!"], out=[], err=[], sh=[DEAD, WAIT137]),
    R("C-Step10-058", "kill -9 $!", pre=["sleep 60 &"], pre_sh=["kill -0 $!"], out=[], err=[], sh=[DEAD, WAIT137]),
    R("C-Step10-059", "kill -s SIGKILL $!", pre=["sleep 60 &"], pre_sh=["kill -0 $!"], out=[], err=[], sh=[DEAD, WAIT137]),
    R("C-Step10-060", "sleep 60 & kill -s 9 $!; wait $!; echo $?", out=["137"]),
    R("C-Step10-061", "sleep 60 &", out=[], err=[], sh=["kill -0 $!", '[ -n "$!" ]']),
    R("C-Step10-062", "kill -s 9 $!", out=[], err=[], sh=[DEAD]),
    R("C-Step10-063", "wait $!; echo $?", out=["137"]),
    R("C-Step10-064", "sleep 60 &", out=[], err=[], sh=["kill -0 $!"]),
    R("C-Step10-065", "kill -9 $!", out=[], err=[], sh=[DEAD]),
    R("C-Step10-066", "wait $!; echo $?", out=["137"]),
    R("C-Step10-067", "sleep 60 &", out=[], err=[], sh=["kill -0 $!"]),
    R("C-Step10-068", "kill -s SIGKILL $!", out=[], err=[], sh=[DEAD]),
    R("C-Step10-069", "wait $!; echo $?", out=["137"]),
    R("C-Step10-070", "wait $!; echo $?", pre=["sleep 60 & kill -s 9 $!"], out=["137"]),
    R("C-Step10-071", "kill -l 9", out=["KILL"], err=[]),
], cwd="~/practice/admin/signals")

FOUR = ("ls foo && ls bar 2>/dev/null; echo $?; ls foo || ls bar 2>/dev/null; echo $?; "
        "ls bar 2>/dev/null && ls foo; echo $?; ls bar 2>/dev/null || ls foo; echo $?")
SWAPPED = ("ls bar && ls foo 2>/dev/null; echo $?; ls bar || ls foo 2>/dev/null; echo $?; "
           "ls foo 2>/dev/null && ls bar; echo $?; ls foo 2>/dev/null || ls bar; echo $?")
NOBAR = r"ls: cannot access 'bar': No such file or directory"

status = Scenario("admin/status", "status", [
    R("C-Step10-072", "ls foo", out=["foo"], err=[]),
    R("C-Step10-073", "echo $?", out=["0"], err=[]),
    R("C-Step10-074", "ls bar", out=[], err=[NOBAR.replace("\\", "")], diag=r"ls: cannot access 'bar'"),
    R("C-Step10-075", "echo $?", out=["2"], err=[]),
    R("C-Step10-076", "touch foo; ls foo; echo $?; ls bar; echo $?", out=["foo", "0", "2"], err_re=[NOBAR]),
    R("C-Step10-077", "touch foo", out=[], err=[], sh=["[ -f foo ]"]),
    R("C-Step10-078", "ls foo; echo $?", out=["foo", "0"], err=[]),
    R("C-Step10-079", "ls bar; echo $?", out=["2"], err_re=[NOBAR]),
    R("C-Step10-080", "ls foo; echo $?; ls bar; echo $?", out=["foo", "0", "2"], err_re=[NOBAR]),
    R("C-Step10-081", "ls bar 2>/dev/null; echo $?", out=["2"], err=[]),
    R("C-Step10-082", "ls foo && ls bar", out=["foo"], diag=NOBAR),
    R("C-Step10-083", "echo $?", out=["2"], err=[]),
    R("C-Step10-084", "ls foo || ls bar", out=["foo"], err=[]),
    R("C-Step10-085", "echo $?", out=["0"], err=[]),
    R("C-Step10-086", "ls bar && ls foo", out=[], diag=NOBAR),
    R("C-Step10-087", "echo $?", out=["2"], err=[]),
    R("C-Step10-088", "ls bar || ls foo", out=["foo"], err_re=[NOBAR]),
    R("C-Step10-089", "echo $?", out=["0"], err=[]),
    R("C-Step10-090", "true", out=[], err=[]),
    R("C-Step10-091", "echo $?", out=["0"], err=[]),
    R("C-Step10-092", "false", out=[], err=[], diag_class="silent failure: exit status 1, no message"),
    R("C-Step10-093", "echo $?", out=["1"], err=[]),
    R("C-Step10-094", "touch foo; " + FOUR, out=["foo", "2", "foo", "0", "2", "foo", "0"], err=[]),
    R("C-Step10-095", "touch foo", out=[], err=[], sh=["[ -f foo ]"]),
    R("C-Step10-096", "ls foo && ls bar 2>/dev/null; echo $?", out=["foo", "2"], err=[]),
    R("C-Step10-097", "ls foo || ls bar 2>/dev/null; echo $?", out=["foo", "0"], err=[]),
    R("C-Step10-098", "ls bar 2>/dev/null && ls foo; echo $?", out=["2"], err=[]),
    R("C-Step10-099", "ls bar 2>/dev/null || ls foo; echo $?", out=["foo", "0"], err=[]),
    R("C-Step10-100", FOUR, out=["foo", "2", "foo", "0", "2", "foo", "0"], err=[]),
    R("C-Step10-101", "rm foo; touch bar; " + SWAPPED, out=["bar", "2", "bar", "0", "2", "bar", "0"], err=[]),
    R("C-Step10-102", "true; echo $?; false; echo $?", out=["0", "1"], err=[]),
], cwd="~/practice/admin/status")

SCENARIOS = [signals, status]
