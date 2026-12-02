"""locate, find, and the PATH examples (Step10.md, rows 026-046)."""
from engine import R, Scenario
from _h import ls_long, STRICT

locate = Scenario("admin/locate", "locate", [
    R("C-Step10-026", "locate md5", out_re=[r"^/usr/bin/md5sum$"], err=[],
      py=[lambda r: len(r.lines) > 3, lambda r: all(l.startswith("/") and "md5" in l for l in r.lines)]),
    R("C-Step10-027", "mkdir lib; touch lib/md5demo.txt lib/other.txt; find . -name 'md5*'",
      out=["./lib/md5demo.txt"], err=[], sh=["rm -rf lib"]),   # the next three rows run these lines one by one
    R("C-Step10-028", "mkdir lib", out=[], err=[], sh=["[ -d lib ]"]),
    R("C-Step10-029", "touch lib/md5demo.txt lib/other.txt", out=[], err=[],
      sh=["[ -f lib/md5demo.txt ] && [ ! -s lib/md5demo.txt ]", "[ -f lib/other.txt ] && [ ! -s lib/other.txt ]"]),
    R("C-Step10-030", "find . -name 'md5*'", out=["./lib/md5demo.txt"], err=[],
      sh=["[ \"$(command -v find)\" = /usr/bin/find ]"]),
    R("C-Step10-031", "find . -name 'md5*'", out=["./lib/md5demo.txt"], err=[],
      sh=["[ -e lib/other.txt ]"], out_not=["other.txt"]),
    R("C-Step10-032", "locate md5demo", out=[], err=[], diag_class="no match: locate prints nothing, status 1",
      pre_sh=["[ -f lib/md5demo.txt ]"]),
    R("C-Step10-033", "sudo updatedb; locate md5demo", as_user="priv", err=[],
      out_re=[r"^/home/learner/practice/admin/locate/lib/md5demo\.txt$"], out_not=["other.txt"],
      sh=["locate -c md5demo | grep -qx 1"]),
], cwd="~/practice/admin/locate", prepare_as="priv", root_cwd="/root", user="learner")

# Alone in its own scenario: as long as a learner process with dropped capabilities is alive,
# root without CAP_SYS_PTRACE cannot read its /proc entries and find / exits 1.
findall = Scenario("admin/findall", "locate", [
    R("C-Step10-034", "find / -name '*md5*' 2>/dev/null", as_user="root", out_re=[r"^/usr/bin/md5sum$"], err=[],
      py=[lambda r: all(l.startswith("/") and "md5" in l for l in r.lines)],
      # the learner gets the same matches, plus Permission denied lines and exit status 1
      sh=[STRICT + " find / -name '*md5*' 2>&1 >/dev/null | grep -q 'Permission denied'"]),
], cwd="/root", root_cwd="/root", user="root")

foo_book = Scenario("admin/foo-book", "foo-book", [
    R("C-Step10-035", "ls -l foo", out_re=[ls_long("-rwxrwx---", "foo")], err=[]),
    R("C-Step10-036", "foo", out=[], diag=r"foo: command not found", sh=["[ -x foo ]", '[ "$PWD" = "$HOME" ]']),
    R("C-Step10-037", "$HOME/foo", out=["foo ran"], err=[]),
    R("C-Step10-038", "./foo", out=["foo ran"], err=[]),
], cwd="~")

foo_try = Scenario("admin/foo-try", "foo-try", [
    R("C-Step10-039", "printf '#!/bin/bash\\necho foo ran\\n' > foo; chmod +x foo; foo; ./foo; \"$PWD/foo\"",
      out=["foo ran", "foo ran"], err_re=[r"foo: command not found"], sh=["rm -f foo"]),
    R("C-Step10-040", "printf '#!/bin/bash\\necho foo ran\\n' > foo", out=[], err=[],
      sh=['[ "$(cat foo)" = "$(printf \'#!/bin/bash\\necho foo ran\')" ]', '[ "$(wc -l < foo)" = 2 ]']),
    R("C-Step10-041", "chmod +x foo", out=[], err=[], sh=["[ -x foo ]"]),
    R("C-Step10-042", "foo", out=[], diag=r"foo: command not found", sh=["[ -x foo ]"]),
    R("C-Step10-043", "./foo", out=["foo ran"], err=[]),
    R("C-Step10-044", "\"$PWD/foo\"", out=["foo ran"], err=[]),
    R("C-Step10-045", "foo; ./foo; \"$PWD/foo\"", out=["foo ran", "foo ran"], err_re=[r"foo: command not found"]),
    R("C-Step10-046", "echo $PATH", out_re=[r"^/"], err=[],
      py=[lambda r: "." not in r.out.strip().split(":") and "" not in r.out.strip().split(":")]),
], cwd="~/practice/admin/foo-try")

SCENARIOS = [locate, findall, foo_book, foo_try]
