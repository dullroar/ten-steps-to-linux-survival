"""Orientation to listing: Step02.md up to the Foo listing trail (rows 001-032)."""
from engine import R, Scenario
from _h import ls_row, has_line

HOME = "/home/learner"
BOOK_START = "Practice root ready: " + HOME + "/practice"

orientation = Scenario("files/orientation", "orientation", [
    R("C-Step02-001", "ls /",
      out_re=[r"^etc$", r"^usr$", r"^bin$", r"^home$"]),
    R("C-Step02-002", "cd ~/practice",
      out=[], err=[], sh=['[ "$PWD" = "$HOME/practice" ]']),
    # the printed `start` runs from the book directory; the practice root is removed first
    R("C-Step02-003", "bash exercises/linux/workspace.sh start",
      pre=["cd /book", 'rm -rf "$HOME/practice"'],
      out=[BOOK_START], err=[],
      sh=['test -f "$HOME/practice/.practice-root"', 'test -f "$HOME/practice/Foo/d/e"',
          'test -f "$HOME/practice/Foo/a" -a -f "$HOME/practice/Foo/b" -a -f "$HOME/practice/Foo/c"',
          '[ "$(ls "$HOME/practice/Invoices" | wc -l)" = 3 ]',
          # a second run changes nothing (idempotent)
          '[ "$(bash exercises/linux/workspace.sh start)" = "Practice root ready: $HOME/practice" ]',
          '[ "$(ls "$HOME/practice/Foo")" = "$(printf "a\\nb\\nc\\nd")" ]']),
    R("C-Step02-004", "cd ~/practice",
      out=[], err=[], sh=['[ "$PWD" = "$HOME/practice" ]']),
    R("C-Step02-005", "ls / | grep -x -e etc -e usr", out=["etc", "usr"]),
    R("C-Step02-006", "ls / | grep -x -e etc -e usr", out=["etc", "usr"]),
    R("C-Step02-007", "ls /usr", out_re=[r"^bin$", r"^lib$", r"^share$"],
      sh=["ls /usr/bin | grep -qx ls"]),
    R("C-Step02-008", "bash exercises/linux/workspace.sh reset",
      pre=['cd ~/practice && touch scratch-file && mkdir Lab && echo damaged > Foo/a && cd /book'],
      out=[BOOK_START], err=[],
      sh=['! test -e "$HOME/practice/scratch-file"', '! test -e "$HOME/practice/Lab"',
          '[ ! -s "$HOME/practice/Foo/a" ]', 'test -f "$HOME/practice/.practice-root"',
          'test -f "$HOME/practice/Invoices/FarmTractors"']),
])

NAME_FOO = ls_row(r"d[rwx-]{9}", "Foo")
NAME_INV = ls_row(r"d[rwx-]{9}", "Invoices")

listing = Scenario("files/listing", "listing", [
    # illustrative fences: cwd ~/practice stands for the printed ~ prompt
    R("C-Step02-009", "ls", out_set=["Foo", "Invoices"]),
    R("C-Step02-010", "ls -a",
      out=[".", "..", "Foo", "Invoices", ".practice-root"]),
    R("C-Step02-011", "ls -l",
      py=[lambda r: r.lines[0].startswith("total ")],
      out_re=[NAME_FOO, NAME_INV]),
    R("C-Step02-012", "ls -al",
      out_re=[r"^total \d+$", ls_row(r"d[rwx-]{9}", "."), ls_row(r"d[rwx-]{9}", ".."),
              ls_row(r"-rw-r--r--", ".practice-root"), NAME_FOO, NAME_INV],
      py=[lambda r: r.lines[1].endswith(" .") and r.lines[2].endswith(" ..")]),
    # Try it: the practice Foo
    R("C-Step02-013", "cd Foo", out=[], sh=['[ "$PWD" = "$HOME/practice/Foo" ]'], pre=["cd ~/practice"]),
    R("C-Step02-014", "cd Foo", pre=["cd ~/practice"], out=[], sh=['[ "$PWD" = "$HOME/practice/Foo" ]']),
    R("C-Step02-015", "ls", out=["a", "b", "c", "d"]),
    R("C-Step02-016", "ls -a", out=[".", "..", "a", "b", "c", "d"]),
    R("C-Step02-017", "ls -l",
      out_re=[r"^total 4$", ls_row("-rw-r--r--", "a", size="0", links="1"), ls_row("-rw-r--r--", "b", size="0", links="1"),
              ls_row("-rw-r--r--", "c", size="0", links="1"), ls_row("drwxr-xr-x", "d", size="4096", links="2")]),
    R("C-Step02-018", "ls -al",
      out_re=[r"^total \d+$", ls_row("drwxr-xr-x", "."), ls_row("drwxr-xr-x", ".."),
              ls_row("-rw-r--r--", "a"), ls_row("-rw-r--r--", "b"), ls_row("-rw-r--r--", "c"), ls_row("d[rwx-]{9}", "d")],
      py=[lambda r: [l.split()[-1] for l in r.lines[1:]] == [".", "..", "a", "b", "c", "d"]]),
    R("C-Step02-019", "ls; ls -a; ls -l",
      out_re=[r"^a$", r"^\.\.$", ls_row("-rw-r--r--", "a"), ls_row("d[rwx-]{9}", "d")],
      py=[lambda r: r.lines[:4] == ["a", "b", "c", "d"] and r.lines[4:10] == [".", "..", "a", "b", "c", "d"]]),
    R("C-Step02-020", "ls -l",
      py=[lambda r: all(l.split()[2] == "learner" and l.split()[3] == "learner" for l in r.lines[1:])],
      sh=['[ "$(ls -l | awk \'NR==2 {print $3}\')" = "$(id -un)" ]',
          '[ "$(ls -l | awk \'NR==2 {print $4}\')" = "$(id -gn)" ]']),
])

SCENARIOS = [orientation, listing]

RECURSIVE_FOO = [".:", "a", "b", "c", "d", "", "./d:", "e"]

parameters = Scenario("files/parameters", "parameters", [
    # `diff <(ls -a) <(ls --all)` where a hidden file makes -a and --all visibly list it
    R("C-Step02-021", "diff <(ls -a) <(ls --all)", out=[], err=[],
      pre_sh=["ls -a | grep -qx .practice-root"]),
    R("C-Step02-022", "rm --recursive --force *", pre=["cd ~/sandbox/rm-demo"], out=[], err=[],
      pre_sh=["test -f x -a -f y -a -f sub/z"], sh=['[ -z "$(ls -A)" ]']),
    R("C-Step02-023", "ls -r", pre=["cd ~/practice"], out=["Invoices", "Foo"]),
    R("C-Step02-024", "tar xvf backup.tar", pre=["cd ~/sandbox/untar"],
      out_set=["Foo/", "Foo/a", "Foo/b", "Foo/c", "Foo/d/", "Foo/d/e"], err=[],
      pre_sh=["[ ! -e Foo ]"], sh=["test -f Foo/d/e -a -f Foo/a -a -f Foo/b -a -f Foo/c"]),
    R("C-Step02-025", "ls --recursive --almost-all --ignore-backups", pre=["cd ~/sandbox/lsdemo"],
      pre_sh=["test -e 'x~'"], out=RECURSIVE_FOO, out_not=["x~"]),
    R("C-Step02-026", "cd ~/practice/Foo", pre=["cd ~/practice"], out=[],
      sh=['[ "$PWD" = "$HOME/practice/Foo" ]']),
    R("C-Step02-027", "ls -r", out=["d", "c", "b", "a"]),
    R("C-Step02-028", "ls -R", out=RECURSIVE_FOO),
    R("C-Step02-029", "ls -a > /dev/null", out=[], err=[]),
    R("C-Step02-030", "diff <(ls -a) <(ls --all)", out=[], err=[]),
    R("C-Step02-031", "ls -r; ls -R; diff <(ls -a) <(ls --all)",
      out=["d", "c", "b", "a"] + RECURSIVE_FOO),
    R("C-Step02-032", "ls --reverse; ls --recursive",
      out=["d", "c", "b", "a"] + RECURSIVE_FOO,
      sh=["[ \"$(ls --reverse)\" = \"$(ls -r)\" ]", "[ \"$(ls --recursive)\" = \"$(ls -R)\" ]"]),
])

SCENARIOS.append(parameters)
