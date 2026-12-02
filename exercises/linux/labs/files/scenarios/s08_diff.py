"""diff (rows 371-386)."""
import re

from engine import R, Scenario
from _h import printed

ORIG = ["FOO=1", "", "SOME=THINGS", "STAY=THE", "SAME=ALWAYS", "", "BAR=Xyzzy"]
NEW = ["FOO=2", "", "SOME=THINGS", "STAY=THE", "SAME=ALWAYS", ""]
HUNK = ["1c1", "< FOO=1", "---", "> FOO=2", "7d6", "< BAR=Xyzzy"]


def paragraph_diff(r):
    """diff Step02.bak Step02.md prints the added paragraph: `NNNaMMM,PPP` and `> ` lines."""
    if len(r.lines) < 2 or not re.match(r"^\d+a\d+,\d+$", r.lines[0]):
        return False
    added = r.lines[1:]
    return all(l.startswith("> ") for l in added) and "diff" in added[0] and len(added) == 4


diff = Scenario("files/diff", "diff", [
    # The book shows the author's own Step02.bak. The lesson makes one (this chapter without the
    # introductory paragraph), so the printed command runs as printed and exits 1.
    R("C-Step02-371", "diff Step02.bak Step02.md", pre=["cd ~/sandbox/diff"], pre_sh=["test -f Step02.bak -a -f Step02.md"],
      err=[], py=[paragraph_diff], diag=("out", r"^\d+a\d+,\d+$"),
      sh=['[ "$(diff Step02.bak Step02.md | grep -c "^> ")" = 4 ]', '! diff -q Step02.bak Step02.md >/dev/null']),
    R("C-Step02-372", "cat orig.conf", out=ORIG),
    R("C-Step02-373", "cat new.conf", out=NEW),
    R("C-Step02-374", "diff orig.conf new.conf", out=HUNK, err=[], diag=("out", r"^1c1$")),
    # ---- the Try it, in ~/practice/scratch
    R("C-Step02-375", "cd ~/practice/scratch", pre=["cd ~/practice"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/scratch" ]']),
    R("C-Step02-376", "cd ~/practice/scratch", pre=["cd ~/practice"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/scratch" ]']),
    R("C-Step02-377", r"printf 'FOO=1\n\nSOME=THINGS\nSTAY=THE\nSAME=ALWAYS\n\nBAR=Xyzzy\n' > orig.conf", out=[], err=[],
      sh=['[ "$(wc -l < orig.conf)" = 7 ]', '[ "$(sed -n 7p orig.conf)" = BAR=Xyzzy ]']),
    R("C-Step02-378", r"printf 'FOO=2\n\nSOME=THINGS\nSTAY=THE\nSAME=ALWAYS\n\n' > new.conf", out=[], err=[],
      sh=['[ "$(wc -l < new.conf)" = 6 ]', '[ -z "$(sed -n 6p new.conf)" ]']),
    R("C-Step02-379", "cat orig.conf", out=ORIG),
    R("C-Step02-380", "cat new.conf", out=NEW),
    R("C-Step02-381", "diff orig.conf new.conf", out=HUNK, err=[], diag=("out", r"^1c1$")),
    R("C-Step02-382", "echo $?", out=["1"]),
    R("C-Step02-383", "diff orig.conf orig.conf", out=[], err=[]),
    R("C-Step02-384", "echo $?", out=["0"]),
    R("C-Step02-385", "diff orig.conf new.conf; echo $?", out=HUNK + ["1"], err=[]),
    R("C-Step02-386", "diff orig.conf new.conf", pre=["sed -i 's/FOO=2/FOO=3/' new.conf"],
      out=["1c1", "< FOO=1", "---", "> FOO=3", "7d6", "< BAR=Xyzzy"], err=[], diag=("out", r"^1c1$")),
])

SCENARIOS = [diff]
