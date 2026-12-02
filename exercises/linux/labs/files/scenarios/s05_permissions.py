"""Permissions: listing, chown/chgrp/chmod at a root prompt, and the Try it (rows 201-240).

The `#` prompt blocks run in a root session (the root exercise environment, a real user and
group `git`). The Try it and the denial rows run as the learner with no capabilities."""
from engine import R, Scenario
from _h import ls_row, DATE

FOO17 = lambda mode, owner, group: ls_row(mode, "foo", links="1", owner=owner, group=group, size="17")
ROOT = dict(as_user="root")


def mode_of(r):
    return r.lines[1].split()[0]


permissions = Scenario("files/permissions", "permissions", [
    R("C-Step02-201", "ls -l /etc/init.d",
      out_re=[r"^total \d+$", r"^-rwxr-xr-x +1 root root +\d+ " + DATE + " cron$"],
      py=[lambda r: all(l.split()[2:4] == ["root", "root"] for l in r.lines[1:]),
          lambda r: all(l[0] in "-l" for l in r.lines[1:])]),
    # ---- root prompt: chown, chgrp, chmod on foo (17 bytes, 744, root:root)
    R("C-Step02-202", "ls -l", out_re=[r"^total 4$", FOO17("-rwxr--r--", "root", "root")], **ROOT),
    R("C-Step02-203", "chown git foo", out=[], err=[], sh=['[ "$(stat -c %U:%G foo)" = git:root ]'], **ROOT),
    R("C-Step02-204", "ls -l", out_re=[r"^total 4$", FOO17("-rwxr--r--", "git", "root")], **ROOT),
    R("C-Step02-205", "chgrp git foo", out=[], err=[], sh=['[ "$(stat -c %U:%G foo)" = git:git ]'], **ROOT),
    R("C-Step02-206", "ls -l", out_re=[r"^total 4$", FOO17("-rwxr--r--", "git", "git")], **ROOT),
    R("C-Step02-207", "chmod g+x,o-r foo", out=[], err=[], sh=['[ "$(stat -c %A foo)" = -rwxr-x--- ]'], **ROOT),
    R("C-Step02-208", "ls -l", out_re=[r"^total 4$", FOO17("-rwxr-x---", "git", "git")], **ROOT),
    R("C-Step02-210", "chmod u+rwx,g+rwx,o- foo", out=[], err=[], sh=['[ "$(stat -c %A foo)" = -rwxrwx--- ]'], **ROOT),
    R("C-Step02-211", "ls -l", out_re=[r"^total 4$", FOO17("-rwxrwx---", "git", "git")], **ROOT),
    R("C-Step02-212", "chmod 770 foo", pre=["chmod 750 foo"], pre_sh=['[ "$(stat -c %A foo)" = -rwxr-x--- ]'],
      out=[], err=[], sh=['[ "$(stat -c %A foo)" = -rwxrwx--- ]', '[ "$(stat -c %a foo)" = 770 ]'], **ROOT),
    R("C-Step02-213", "ls -l", out_re=[r"^total 4$", FOO17("-rwxrwx---", "git", "git")], **ROOT),
    # ---- root prompt: marking a file as executable (a new foo)
    R("C-Step02-214", 'echo "echo Hello world" > foo', pre=["rm -f foo"], pre_sh=["[ ! -e foo ]"], out=[], err=[],
      sh=['[ "$(cat foo)" = "echo Hello world" ]', '[ "$(stat -c "%s %U:%G %a" foo)" = "17 root:root 644" ]'], **ROOT),
    R("C-Step02-215", "ls -l", out_re=[r"^total 4$", FOO17("-rw-r--r--", "root", "root")], **ROOT),
    R("C-Step02-216", "./foo", out=[], diag=r"\./foo: Permission denied", sh=['[ "$(stat -c %a foo)" = 644 ]'], **ROOT),
    R("C-Step02-217", "chmod u+x foo", out=[], err=[], sh=['[ "$(stat -c %A foo)" = -rwxr--r-- ]'], **ROOT),
    R("C-Step02-218", "ls -l", out_re=[r"^total 4$", FOO17("-rwxr--r--", "root", "root")], **ROOT),
    R("C-Step02-219", "./foo", out=["Hello world"], err=[], **ROOT),
    # ---- Try it, as the learner, from ~/practice/Lab/Baz
    R("C-Step02-220", "ls -l /etc | head -n 5", pre=["cd ~/practice/Lab/Baz"],
      py=[lambda r: len(r.lines) == 5 and r.lines[0].startswith("total ")]),
    R("C-Step02-221", "ls -l /etc | head -n 5",
      py=[lambda r: len(r.lines) == 5, lambda r: r.lines[0].startswith("total "),
          lambda r: all(__import__("re").match(r"^[-dlcbps][rwxsStT-]{9}[.+]? +\d+ \S+ \S+ +\d+ " + DATE + r" \S", l) for l in r.lines[1:])]),
    R("C-Step02-222", "ls -ld /usr/bin", out_re=[r"^drwxr-xr-x +\d+ root root +\d+ " + DATE + " /usr/bin$"]),
    R("C-Step02-223", "cd ~/practice/scratch", out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/scratch" ]'],
      pre_sh=['! cd scratch 2>/dev/null'], detail="the original `cd scratch` fails from Lab/Baz (status 1)"),
    R("C-Step02-224", 'echo "echo hi" > foo', out=[], err=[], pre_sh=["[ ! -e foo ]"], sh=['[ "$(cat foo)" = "echo hi" ]']),
    R("C-Step02-225", "chmod 744 foo", out=[], err=[], sh=['[ "$(stat -c %A foo)" = -rwxr--r-- ]']),
    R("C-Step02-226", "ls -l foo", out_re=[ls_row("-rwxr--r--", "foo", links="1", size="8")]),
    R("C-Step02-227", 'chgrp "$(id -gn)" foo', out=[], err=[], sh=['[ "$(stat -c %G foo)" = "$(id -gn)" ]']),
    R("C-Step02-228", "chmod g+x,o-r foo", out=[], err=[], sh=['[ "$(stat -c %A foo)" = -rwxr-x--- ]']),
    R("C-Step02-229", "ls -l foo", out_re=[ls_row("-rwxr-x---", "foo", links="1", size="8")]),
    R("C-Step02-230", "chmod u+rwx,g+rwx,o- foo", out=[], err=[], sh=['[ "$(stat -c %A foo)" = -rwxrwx--- ]']),
    R("C-Step02-231", "ls -l foo", out_re=[ls_row("-rwxrwx---", "foo", links="1", size="8")]),
    R("C-Step02-232", "chmod 770 foo", pre=["chmod 750 foo"], out=[], err=[], sh=['[ "$(stat -c %A foo)" = -rwxrwx--- ]']),
    R("C-Step02-233", "ls -l foo", out_re=[ls_row("-rwxrwx---", "foo", links="1", size="8")]),
    R("C-Step02-234", "ls -l foo", out_re=[ls_row("-rwxrwx---", "foo", links="1", size="8")],
      py=[lambda r: r.lines[0].split()[2] == "learner"], sh=['[ "$(ls -l foo | awk \'{print $3}\')" = "$(id -un)" ]']),
    R("C-Step02-235", "chmod 750 foo", out=[], err=[], sh=["ls -l foo | grep -q '^-rwxr-x---'"]),
    R("C-Step02-236", 'echo "echo Hello world" > foo2', out=[], err=[],
      sh=['[ "$(stat -c "%A %s" foo2)" = "-rw-r--r-- 17" ]']),
    R("C-Step02-237", "./foo2", out=[], diag=r"\./foo2: Permission denied"),
    R("C-Step02-238", "chmod u+x foo2", out=[], err=[], sh=['[ "$(stat -c %A foo2)" = -rwxr--r-- ]']),
    R("C-Step02-239", "./foo2", out=["Hello world"], err=[]),
    R("C-Step02-240", "./foo2", out=["Hello world"], err=[]),
], cwd="~/practice/Lab/Baz", root_cwd="~/sandbox/root-demo", root_prepare=True)

SCENARIOS = [permissions]
