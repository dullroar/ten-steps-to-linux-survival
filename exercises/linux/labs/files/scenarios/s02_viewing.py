"""Viewing files: cat, less, tail, file, stand-in files, tail -f (rows 033-057)."""
import re
import time

from engine import R, K, Scenario, run_as, PROMPT
from _h import printed, numbered

NUMBERS_30 = numbered("line ", 1, 30)


def top_lines(k):
    """The text rows of the screen without the last (status) row of less."""
    return k.screen()[:-1]


# ---- less on a terminal ------------------------------------------------------
def less_basics(k):
    k.type("less local.log")
    k.check_screen(r"^line 9$", "the first screen shows the first lines")
    t = k.text()
    k.check("line 10" not in t and "line 1" in t, "less shows only one screenful, from the top")
    k.key("Space")
    k.check_screen(r"^line 10$", "Space scrolls down one screen")
    k.check("line 1\n" not in k.text() + "\n", "line 1 has scrolled off")
    k.key("NPage")
    k.check_screen(r"^line 19$", "Page Down scrolls down")
    k.key("PPage")
    k.check_screen(r"^line 10$", "Page Up scrolls up")
    k.key("Down")
    k.check_screen(r"^line 19$", "Down arrow scrolls one line")
    k.check(k.screen()[0] == "line 11", "the top row is now line 11")
    k.key("Up")
    k.check(k.screen()[0] == "line 10", "Up arrow scrolls back one line")
    k.key("q")
    k.check_screen(PROMPT, "q quits and the shell prompt returns")
    st = k.status()
    k.check(st == 0, "less exits with status 0 after q (got %s)" % st)
    k.clear()
    k.type("less local.log")
    k.check_screen(r"^line 9$", "less again")
    k.key("Q")
    k.check_screen(PROMPT, "capital Q also quits")
    st2 = k.status()
    k.check(st2 == 0, "less exits with status 0 after Q (got %s)" % st2)
    return {"observed": st}


def less_vi_keys(k):
    k.type("less local.log")
    k.check_screen(r"^line 9$", "less shows the top of the file")
    k.type("/line 2[0-9]")
    k.check_screen(r"^line 20$", "/ searches forward: the first match is at the top")
    k.check(k.screen()[0] == "line 20", "the match line 20 is the top row")
    k.key("n")
    k.check(k.wait(r"^line 21$") and k.screen()[0] == "line 21", "n repeats the search: next match line 21")
    k.key("N")
    k.check(k.wait(r"^line 20$") and k.screen()[0] == "line 20", "N repeats it backward: back to line 20")
    k.type("?line 1[0-9]")
    k.check_screen(r"^line 19$", "? searches backward: the nearest match above is line 19")
    k.check(k.screen()[0] == "line 19", "the backward match is at the top")
    k.key("G")
    k.check_screen(r"\(END\)", "G jumps to the end of the file")
    k.check("line 30" in k.text(), "the last line is on the screen after G")
    k.key("g")
    k.check_screen(r"^line 1$", "g jumps back to the top")
    k.check(k.screen()[0] == "line 1", "the top row is line 1 after g")
    k.key("q")
    k.check_screen(PROMPT, "q quits")
    st = k.status()
    k.check(st == 0, "less exits with status 0 (got %s)" % st)
    return {"observed": st}


# ---- tail -f on a terminal -----------------------------------------------
NEW_LINE = "Dec 13 19:24:01 MtLindsey demo: this line was appended while tail -f was running"


def tail_follow(k):
    k.type("tail -f syslog")
    t = k.check_screen(r"Successfully activated service 'org.freedesktop.nm_dispatcher'", "tail shows the end of syslog")
    log = [l for l in k.history() if l.startswith("Dec 13")]
    k.check(len(log) == 10 and "DHCPREQUEST" not in "\n".join(k.history()), "tail -f starts with the last 10 lines (got %d)" % len(log))
    rc, out, err = run_as("learner", "bash", "-c", 'echo "%s" >> /var/log/syslog' % NEW_LINE)
    k.check(rc == 0, "a second terminal can append a line to syslog: " + err)
    k.check_screen(re.escape(NEW_LINE), "the appended line shows up while tail -f runs")
    k.check(not re.search(PROMPT, k.text().split("\n")[-1]), "tail -f is still running (no prompt)")
    return {"observed": "n/a"}


def tail_ctrl_c(k):
    k.key("C-c")
    k.check_screen(r"\^C", "Ctrl-C is echoed")
    k.check_screen(PROMPT, "the prompt returns")
    st = k.status()
    k.check(st == 130, "the interrupted tail has status 130 (got %s)" % st)
    time.sleep(0.2)
    rc, out, err = run_as("learner", "pgrep", "-x", "tail")
    k.check(rc == 1, "no tail process is left (pgrep said %r)" % out)
    return {"observed": st}


viewing = Scenario("files/viewing", "viewing", [
    R("C-Step02-033", "cat installrdp", out=printed("cat installrdp"),
      err=[], sh=["[ -x installrdp ]", "head -n 1 installrdp | grep -qx '#!/bin/bash'"]),
    K("C-Step02-035", "less local.log", less_basics),
    K("C-Step02-036", "less local.log", less_vi_keys),
    R("C-Step02-037", "tail dmesg", pre=["cd /var/log"], out=printed("tail dmesg"), err=[],
      py=[lambda r: len(r.lines) == 10]),
    R("C-Step02-038", "tail -n 15 dmesg", out=printed("tail -n 15 dmesg"), err=[],
      py=[lambda r: len(r.lines) == 15]),
    K("C-Step02-039", "tail -f syslog", tail_follow, cwd="/var/log"),
    K("C-Step02-040", "Ctrl-C while tail -f is running", tail_ctrl_c, cont=True),
    R("C-Step02-041", "file installrdp", pre=["cd ~/practice"],
      out=["installrdp: Bourne-Again shell script, ASCII text executable"], err=[]),
], term=(200, 10))

standins = Scenario("files/standins", "standins", [
    R("C-Step02-042", "cd ..", cwd=None) if False else R("C-Step02-042", "cd ..", pre=["cd ~/practice/Foo"],
      out=[], err=[], sh=['[ "$PWD" = "$HOME/practice" ]']),
    R("C-Step02-043", "cd ..", pre=["cd ~/practice/Foo"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice" ]']),
    R("C-Step02-044", r"printf '#!/bin/bash\necho first\necho second\n' > sample.sh", out=[], err=[],
      sh=[r"""[ "$(cat sample.sh)" = "$(printf '#!/bin/bash\necho first\necho second')" ]""",
          '[ "$(wc -l < sample.sh)" = 3 ]']),
    R("C-Step02-045", "cat sample.sh", out=["#!/bin/bash", "echo first", "echo second"]),
    R("C-Step02-046", "file sample.sh", out=["sample.sh: Bourne-Again shell script, ASCII text executable"]),
    R("C-Step02-047", "seq 1 30 | sed 's/^/line /' > local.log", out=[], err=[],
      sh=['[ "$(wc -l < local.log)" = 30 ]', '[ "$(head -n 1 local.log)" = "line 1" ]', '[ "$(tail -n 1 local.log)" = "line 30" ]']),
    R("C-Step02-048", "tail local.log", out=numbered("line ", 21, 30)),
    R("C-Step02-049", "tail -n 15 local.log", out=numbered("line ", 16, 30)),
    R("C-Step02-050", "tail -n 15 local.log", out=numbered("line ", 16, 30),
      sh=["[ \"$(cat sample.sh | wc -l)\" = 3 ]", "file sample.sh | grep -q 'Bourne-Again shell script'",
          '[ "$(tail local.log | head -n 1)" = "line 21" ]']),
    R("C-Step02-051", "printf 'Just some words.\\n' > notes; file notes", out=["notes: ASCII text"], err=[],
      sh=['[ "$(cat notes)" = "Just some words." ]']),
    R("C-Step02-052", "tail -f local.log > followed.txt &", out=[], err=[],
      sh=['[ "$(jobs -p | wc -l)" = 1 ]', 'test -e followed.txt',
          'for i in $(seq 40); do pgrep -u "$(id -u)" -x tail >/dev/null && break; sleep 0.1; done; pgrep -u "$(id -u)" -x tail >/dev/null']),
    R("C-Step02-053", "echo appended after start >> local.log", out=[], err=[],
      sh=['[ "$(tail -n 1 local.log)" = "appended after start" ]']),
    R("C-Step02-054", "sleep 1", out=[], err=[],
      sh=['for i in $(seq 40); do grep -q "appended after start" followed.txt && break; sleep 0.1; done; grep -q "appended after start" followed.txt']),
    R("C-Step02-055", "kill %1", out=[], err=[],
      sh=['for i in $(seq 40); do pgrep -u "$(id -u)" -x tail >/dev/null || break; sleep 0.1; done; ! pgrep -u "$(id -u)" -x tail >/dev/null']),
    R("C-Step02-056", "tail -n 1 followed.txt", out=["appended after start"]),
    R("C-Step02-057", "tail -n 1 followed.txt", out=["appended after start"]),
], cwd="~/practice/Foo")

SCENARIOS = [viewing, standins]
