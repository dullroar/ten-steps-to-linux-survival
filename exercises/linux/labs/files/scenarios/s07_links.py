"""Links, df and du, soft links and relative paths (rows 277-370)."""
import re

from engine import R, Scenario
from _h import ls_row, DATE

HOME = "/home/learner"
SOFT_DEE = ls_row("lrwxrwxrwx", "Dee", links="1", size="1", target="d")
SOFT_THESIS = ls_row("lrwxrwxrwx", "MyThesis.doc", links="1", size="1", target="a")


def names(r):
    return [l.split()[-1] if "->" not in l else l.split()[-3] for l in r.lines[1:]]


def link_count(r, name):
    return int(next(l for l in r.lines if l.split()[-1] == name or (len(l.split()) > 3 and l.split()[-3] == name)).split()[1])


links = Scenario("files/links", "links", [
    # ---- soft links, illustrative: ~/sandbox/links-demo (a b c, d/e)
    R("C-Step02-277", "ls -l", pre=["cd ~/sandbox/links-demo"],
      out_re=[r"^total 4$", ls_row("-rw-r--r--", "a", size="0"), ls_row("drwxr-xr-x", "d", size="4096")],
      py=[lambda r: names(r) == ["a", "b", "c", "d"]]),
    R("C-Step02-278", "cd d", out=[], err=[], sh=['[ "$PWD" = "$HOME/sandbox/links-demo/d" ]']),
    R("C-Step02-279", "pwd", out=[HOME + "/sandbox/links-demo/d"]),
    R("C-Step02-280", "cd ..", out=[], err=[], sh=['[ "$PWD" = "$HOME/sandbox/links-demo" ]']),
    R("C-Step02-281", "ln -s a MyThesis.doc", out=[], err=[], sh=["[ -L MyThesis.doc ]", '[ "$(readlink MyThesis.doc)" = a ]']),
    R("C-Step02-282", "ln -s d Dee", out=[], err=[], sh=["[ -L Dee ]", '[ "$(readlink Dee)" = d ]']),
    R("C-Step02-283", "ls -l", out_re=[r"^total 4$", SOFT_DEE, SOFT_THESIS],
      py=[lambda r: names(r) == ["a", "b", "c", "d", "Dee", "MyThesis.doc"]]),
    R("C-Step02-284", "cd Dee", out=[], err=[], sh=['[ "$PWD" = "$HOME/sandbox/links-demo/Dee" ]']),
    R("C-Step02-285", "pwd", out=[HOME + "/sandbox/links-demo/Dee"], sh=['[ "$(pwd -P)" = "$HOME/sandbox/links-demo/d" ]']),
    # ---- hard links, illustrative: the same directory, now with Dee and MyThesis.doc
    R("C-Step02-286", "ls", pre=["cd ~/sandbox/links-demo"], out=["a", "b", "c", "d", "Dee", "MyThesis.doc"]),
    R("C-Step02-287", "ln b B", out=[], err=[], sh=['[ "$(stat -c %h b)" = 2 ]', '[ "$(stat -c %i b)" = "$(stat -c %i B)" ]']),
    R("C-Step02-288", "cd d", out=[], err=[], sh=['[ "$PWD" = "$HOME/sandbox/links-demo/d" ]']),
    R("C-Step02-289", "ln ../b .", out=[], err=[],
      sh=['[ "$(stat -c %h b)" = 3 ]', '[ "$(stat -c %i b)" = "$(stat -c %i ../b)" ]']),
    R("C-Step02-290", "ls -l", out_re=[r"^total 0$", ls_row("-rw-r--r--", "b", links="3", size="0"), ls_row("-rw-r--r--", "e", links="1", size="0")],
      py=[lambda r: names(r) == ["b", "e"]]),
    R("C-Step02-291", "cd ..", out=[], err=[], sh=['[ "$PWD" = "$HOME/sandbox/links-demo" ]']),
    R("C-Step02-292", "ls -l",
      out_re=[r"^total 4$", ls_row("-rw-r--r--", "a", links="1", size="0"), ls_row("-rw-r--r--", "b", links="3", size="0"),
              ls_row("-rw-r--r--", "B", links="3", size="0"), SOFT_DEE, SOFT_THESIS],
      py=[lambda r: names(r) == ["a", "b", "B", "c", "d", "Dee", "MyThesis.doc"]]),
    # ---- the Try it: one soft link and two hard links in the practice Foo
    R("C-Step02-293", "cd ~/practice/Foo", pre=["cd ~/practice"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/Foo" ]']),
    R("C-Step02-294", "cd ~/practice/Foo", pre=["cd ~/practice"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/Foo" ]']),
    R("C-Step02-295", "ln -s a MyThesis.doc", out=[], err=[], pre_sh=["[ ! -e MyThesis.doc ]"], sh=['[ "$(readlink MyThesis.doc)" = a ]']),
    R("C-Step02-296", "ln -s d Dee", out=[], err=[], pre_sh=["[ ! -e Dee ]"], sh=['[ "$(readlink Dee)" = d ]']),
    R("C-Step02-297", "ln b B", out=[], err=[], sh=['[ "$(stat -c %i b)" = "$(stat -c %i B)" ]']),
    R("C-Step02-298", "ln b d/b", out=[], err=[], sh=['[ "$(stat -c %i b)" = "$(stat -c %i d/b)" ]']),
    R("C-Step02-299", "ls -l", out_re=[SOFT_DEE, SOFT_THESIS, ls_row("-rw-r--r--", "b", links="3"), ls_row("-rw-r--r--", "B", links="3")]),
    R("C-Step02-300", "stat -c %i b B MyThesis.doc", err=[],
      py=[lambda r: len(r.lines) == 3 and r.lines[0] == r.lines[1] and r.lines[2] != r.lines[0] and all(x.isdigit() for x in r.lines)]),
    R("C-Step02-301", "stat -c %i b B MyThesis.doc", err=[],
      py=[lambda r: r.lines[0] == r.lines[1] != r.lines[2]],
      sh=["ls -l | grep -q '^l.* Dee -> d$'", "ls -l | grep -q '^l.* MyThesis.doc -> a$'", '[ "$(stat -c %h b)" = 3 ]']),
    R("C-Step02-302", "ls -li", py=[lambda r: len({l.split()[0] for l in r.lines if l.split()[-1] in ("b", "B")}) == 1
                                       and all(l.split()[0].isdigit() for l in r.lines[1:])],
      sh=['[ "$(ls -li b | cut -d" " -f1)" = "$(ls -li d/b | cut -d" " -f1)" ]']),
    # ---- broken soft links and hard links, illustrative: ~/sandbox/links-broken
    R("C-Step02-303", "ls -l", pre=["cd ~/sandbox/links-broken"],
      out_re=[r"^total 4$", ls_row("-rw-r--r--", "b", links="3"), ls_row("-rw-r--r--", "B", links="3"), SOFT_DEE, SOFT_THESIS],
      py=[lambda r: names(r) == ["a", "b", "B", "c", "d", "Dee", "MyThesis.doc"]]),
    R("C-Step02-304", "rm a", out=[], err=[], sh=["[ ! -e a ]"]),
    R("C-Step02-305", "ls -l", out_re=[SOFT_THESIS], py=[lambda r: "a" not in names(r) and "MyThesis.doc" in names(r)]),
    R("C-Step02-306", "cat MyThesis.doc", out=[], diag=r"cat: MyThesis\.doc: No such file or directory",
      sh=["[ -L MyThesis.doc ]"]),
    R("C-Step02-307", 'echo "This is b." > b', out=[], err=[], sh=['[ "$(cat b)" = "This is b." ]']),
    R("C-Step02-308", "cat b", out=["This is b."]),
    R("C-Step02-309", "cat B", out=["This is b."]),
    R("C-Step02-310", "cat d/b", out=["This is b."]),
    R("C-Step02-311", "rm b", pre=["__ino=$(stat -c %i B)"], out=[], err=[],
      sh=["[ ! -e b ]", '[ "$(stat -c %h B)" = 2 ]', '[ "$(stat -c %i B)" = "$__ino" ]']),
    R("C-Step02-312", "cat b", out=[], diag=r"cat: b: No such file or directory"),
    R("C-Step02-313", "cat B", out=["This is b."]),
    R("C-Step02-314", "cat d/b", out=["This is b."]),
    R("C-Step02-315", "rm B", out=[], err=[], sh=["[ ! -e B ]", '[ "$(stat -c %h d/b)" = 1 ]']),
    R("C-Step02-316", "cat d/b", out=["This is b."]),
    R("C-Step02-317", "rm d/b", out=[], err=[],
      sh=["[ ! -e d/b ]", '[ -z "$(find "$PWD" -inum "$__ino")" ]']),
    # ---- the Try it, back in the practice Foo
    R("C-Step02-318", 'echo "This is b." > b', pre=["cd ~/practice/Foo"], out=[], err=[], sh=['[ "$(cat b)" = "This is b." ]']),
    R("C-Step02-319", 'echo "This is b." > b', out=[], err=[], sh=['[ "$(cat b)" = "This is b." ]']),
    R("C-Step02-320", "cat B", out=["This is b."]),
    R("C-Step02-321", "cat d/b", out=["This is b."]),
    R("C-Step02-322", "rm b", out=[], err=[], sh=["[ ! -e b ]"]),
    R("C-Step02-323", "cat b", out=[], diag=r"cat: b: No such file or directory"),
    R("C-Step02-324", "cat B", out=["This is b."]),
    R("C-Step02-325", "rm B", out=[], err=[], sh=["[ ! -e B ]"]),
    R("C-Step02-326", "cat d/b", out=["This is b."]),
    R("C-Step02-327", "rm d/b", out=[], err=[], sh=["[ ! -e d/b ]"]),
    R("C-Step02-328", "rm a", out=[], err=[], sh=["[ ! -e a ]"]),
    R("C-Step02-329", "ls", out=["c", "d", "Dee", "MyThesis.doc"]),
    R("C-Step02-330", "cat MyThesis.doc", out=[], diag=r"cat: MyThesis\.doc: No such file or directory"),
    R("C-Step02-331", "ls", out=["c", "d", "Dee", "MyThesis.doc"], sh=["[ -L MyThesis.doc ]", "[ ! -e MyThesis.doc ]"]),
    R("C-Step02-332", "ls -l", out_re=[SOFT_THESIS], py=[lambda r: "a" not in names(r)]),
    R("C-Step02-333", "bash exercises/linux/workspace.sh restore", pre=["cd /book"],
      out=["Practice root ready: " + HOME + "/practice"], err=[],
      sh=['test -f "$HOME/practice/Foo/a" -a -f "$HOME/practice/Foo/b" -a -f "$HOME/practice/Foo/d/e"',
          'test -L "$HOME/practice/Foo/Dee"', 'test -f "$HOME/practice/.practice-root"']),
])

# ---- df and du -----------------------------------------------------------------
DF_HEAD = r"^Filesystem +1K-blocks +Used +Available +Use% +Mounted on$"
disk = Scenario("files/disk", "disk", [
    R("C-Step02-334", "df", out_re=[DF_HEAD, r" /$", r" /mnt/files-disk$"],
      py=[lambda r: len(r.lines) >= 2],
      # the boundary the chapter describes: a hard link cannot cross file systems
      sh=['ln "$HOME/practice/Foo/a" /mnt/files-disk/a-link 2>&1 | grep -q "Invalid cross-device link"',
          '[ ! -e /mnt/files-disk/a-link ]']),
    R("C-Step02-335", "du", pre=["cd /tmp"],
      py=[lambda r: all(re.match(r"^\d+\t\S", l) for l in r.lines), lambda r: re.match(r"^\d+\t\.$", r.lines[-1]),
          lambda r: any(re.match(r"^\d+\t\./dutest/VS Crashes$", l) for l in r.lines),
          lambda r: any(re.match(r"^\d+\t\./dutest/\.hidden$", l) for l in r.lines)], err=[]),
    R("C-Step02-337", "df", pre=["cd ~/practice"], out_re=[DF_HEAD], py=[lambda r: len(r.lines) >= 2]),
    R("C-Step02-338", "df", out_re=[DF_HEAD], py=[lambda r: len(r.lines) >= 2]),
    R("C-Step02-339", "df .", out_re=[DF_HEAD], py=[lambda r: len(r.lines) == 2 and r.lines[1].split()[-1] == "/"]),
    R("C-Step02-340", "cd ~/practice", out=[], err=[], sh=['[ "$PWD" = "$HOME/practice" ]']),
    R("C-Step02-341", "du", err=[],
      py=[lambda r: all(re.match(r"^\d+\t\S", l) for l in r.lines), lambda r: re.match(r"^\d+\t\.$", r.lines[-1]),
          lambda r: {l.split("\t")[1] for l in r.lines} >= {"./Foo", "./Foo/d", "./Invoices", "."}]),
    R("C-Step02-342", "du -s .", err=[], py=[lambda r: len(r.lines) == 1 and re.match(r"^\d+\t\.$", r.lines[0])]),
    R("C-Step02-343", "df", out_re=[DF_HEAD], py=[lambda r: len(r.lines) >= 2],
      sh=['[ "$(du -s . | cut -f2)" = . ]', '[ "$(du | cut -f2 | grep -c .)" -ge 3 ]']),
    R("C-Step02-344", "df -h; du -h", err=[],
      out_re=[r"^Filesystem +Size +Used +Avail +Use% +Mounted on$", r"^\S+\t\.$", r"^\d[\d.]*[KMG]?\t\./Foo$"]),
    R("C-Step02-345", "bash exercises/linux/workspace.sh restore", pre=["cd /book"],
      out=["Practice root ready: " + HOME + "/practice"], err=[],
      sh=['test -f "$HOME/practice/Foo/d/e"', 'test -f "$HOME/practice/.practice-root"']),
])

# ---- soft links and relative paths --------------------------------------------
softpaths = Scenario("files/softpaths", "softpaths", [
    R("C-Step02-346", "cd Foo", pre=["cd ~/sandbox/softlinks"], out=[], err=[], sh=['[ "$PWD" = "$HOME/sandbox/softlinks/Foo" ]']),
    R("C-Step02-347", "rm -rf *", pre_sh=["test -f a -a -f d/e"], out=[], err=[], sh=['[ -z "$(ls -A)" ]']),
    R("C-Step02-348", "cd ..", out=[], err=[], sh=['[ "$PWD" = "$HOME/sandbox/softlinks" ]']),
    R("C-Step02-349", "cd Foo", out=[], err=[], sh=['[ "$PWD" = "$HOME/sandbox/softlinks/Foo" ]']),
    R("C-Step02-350", "pwd", out=[HOME + "/sandbox/softlinks/Foo"]),
    R("C-Step02-351", "rm -rf *", out=[], err=[], sh=['[ -z "$(ls -A)" ]']),
    R("C-Step02-352", "mkdir d", out=[], err=[], sh=["[ -d d ]"]),
    R("C-Step02-353", "touch a b c d/e", out=[], err=[], sh=["test -f a -a -f b -a -f c -a -f d/e"]),
    R("C-Step02-354", "ln -s . d/f", out=[], err=[], sh=['[ "$(readlink d/f)" = . ]']),
    R("C-Step02-355", "ls d/f", out=["e", "f"]),
    R("C-Step02-356", "ln -s .. d/g", out=[], err=[], sh=['[ "$(readlink d/g)" = .. ]']),
    R("C-Step02-357", "ls d/g", out=["a", "b", "c", "d"]),
    R("C-Step02-359", "cd ~/practice/Foo", pre=["cd ~/practice"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/Foo" ]']),
    R("C-Step02-360", "cd ~/practice/Foo", pre=["cd ~/practice"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/Foo" ]']),
    R("C-Step02-361", "rm -rf *", out=[], err=[], sh=['[ -z "$(ls -A)" ]']),
    R("C-Step02-362", "mkdir d", out=[], err=[], sh=["[ -d d ]"]),
    R("C-Step02-363", "touch a b c d/e", out=[], err=[], sh=["test -f a -a -f b -a -f c -a -f d/e"]),
    R("C-Step02-364", "ln -s . d/f", out=[], err=[], sh=['[ "$(readlink d/f)" = . ]']),
    R("C-Step02-365", "ls d/f", out=["e", "f"]),
    R("C-Step02-366", "ln -s .. d/g", out=[], err=[], sh=['[ "$(readlink d/g)" = .. ]']),
    R("C-Step02-367", "ls d/g", out=["a", "b", "c", "d"]),
    # d/f is d itself, and d now also holds g, so `ls d/f` lists e f g (it listed e f before g existed: row 365)
    R("C-Step02-368", "ls d/f; ls d/g", out=["e", "f", "g", "a", "b", "c", "d"],
      sh=['[ "$(stat -L -c %i d/f)" = "$(stat -c %i d)" ]']),
    R("C-Step02-369", "ls d/g/d/g", out=["a", "b", "c", "d"], sh=['[ "$(stat -L -c %i d/g/d/g)" = "$(stat -c %i .)" ]']),
    R("C-Step02-370", "bash exercises/linux/workspace.sh restore", pre=["cd /book"],
      out=["Practice root ready: " + HOME + "/practice"], err=[],
      sh=['test -f "$HOME/practice/Foo/a" -a -f "$HOME/practice/Foo/b" -a -f "$HOME/practice/Foo/c" -a -f "$HOME/practice/Foo/d/e"',
          'test -f "$HOME/practice/.practice-root"']),
])

SCENARIOS = [links, disk, softpaths]
