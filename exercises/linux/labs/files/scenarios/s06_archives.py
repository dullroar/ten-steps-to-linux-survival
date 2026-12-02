"""zip, unzip and tar (rows 241-276)."""
import re

from engine import R, K, Scenario, PROMPT
from _h import ls_row

FOO_MEMBERS = ["Foo/", "Foo/a", "Foo/b", "Foo/c", "Foo/d/", "Foo/d/e"]
ADDING = ["  adding: %s (stored 0%%)" % m for m in FOO_MEMBERS]
TRAIL_MEMBERS = FOO_MEMBERS + ["Foo/Bar/", "Foo/Xyzzy/", "Foo/Xyzzy/Something/"]
STAR_MEMBERS = ["Foo/a", "Foo/b", "Foo/c", "Foo/d/", "Foo/d/e"]          # Foo/* does not name Foo/ itself


def unzip_replace_all(k):
    """The reader types `unzip Foo`; the files exist, so unzip asks; the reader answers A."""
    k.type("echo changed > Foo/a; ls -s Foo/a")
    k.check_screen(r"^[1-9]\d* Foo/a$", "Foo/a now holds data (the file differs from the archive)")
    k.clear()
    k.type("unzip Foo")
    t = k.check_screen(r"replace Foo/\S+\? \[y\]es, \[n\]o, \[A\]ll, \[N\]one, \[r\]ename:", "unzip asks before it replaces")
    k.check("Archive:  Foo.zip" in t, "unzip names the archive it found for `Foo`")
    k.type("A")
    k.check_screen(PROMPT, "unzip extracts everything and the prompt returns")
    t = "\n".join(k.history())
    got = sorted(re.findall(r"(?:extracting|inflating): (Foo/\S+)", t))
    k.check(got == ["Foo/a", "Foo/b", "Foo/c", "Foo/d/e"], "unzip reports each file it extracted: %s" % got)
    st = k.status()
    k.check(st == 0, "unzip exits with status 0 (got %s)" % st)
    k.clear()
    k.type("ls -s Foo/a")
    k.check_screen(r"^0 Foo/a$", "answer A replaced Foo/a with the archived (empty) file")
    return {"observed": st}


archives = Scenario("files/archives", "archives", [
    R("C-Step02-241", "cd Foo", pre=["cd ~/sandbox/zip-demo"], pre_sh=["[ -d Foo -a -z \"$(ls -A Foo)\" ]"],
      out=[], err=[], sh=['[ "$PWD" = "$HOME/sandbox/zip-demo/Foo" ]']),
    R("C-Step02-242", "touch a b c", out=[], err=[], sh=['[ "$(ls)" = "$(printf "a\\nb\\nc")" ]']),
    R("C-Step02-243", "mkdir d", out=[], err=[], pre_sh=["[ ! -e d ]"], sh=["[ -d d ]"]),
    R("C-Step02-244", "touch d/e", out=[], err=[], sh=["[ -f d/e ]"]),
    R("C-Step02-245", "cd ..", out=[], err=[], sh=['[ "$PWD" = "$HOME/sandbox/zip-demo" ]']),
    R("C-Step02-246", "zip -r Foo Foo", out_set=ADDING, err=[],
      sh=["[ -f Foo.zip ]", '[ "$(unzip -Z1 Foo.zip | sort)" = "$(printf "Foo/\\nFoo/a\\nFoo/b\\nFoo/c\\nFoo/d/\\nFoo/d/e")" ]',
          "unzip -tq Foo.zip | grep -q 'No errors'"]),
    R("C-Step02-247", "ls -l Foo.zip", out_re=[ls_row("-rw-r--r--", "Foo.zip", links="1")]),
    K("C-Step02-248", "unzip Foo", unzip_replace_all, cwd="~/sandbox/zip-demo"),
    # ---- tar: the illustrative blocks, in ~/sandbox/tar-demo (Foo holds a b c d/e)
    R("C-Step02-250", "tar cvf Foo.tar Foo/*", pre=["cd ~/sandbox/tar-demo"], out_set=STAR_MEMBERS, err=[],
      sh=['[ "$(stat -c %s Foo.tar)" = 10240 ]',
          '[ "$(tar tf Foo.tar | sort)" = "$(printf "Foo/a\\nFoo/b\\nFoo/c\\nFoo/d/\\nFoo/d/e")" ]']),
    R("C-Step02-251", "ls -l Foo.tar", out_re=[ls_row("-rw-r--r--", "Foo.tar", links="1", size="10240")]),
    R("C-Step02-252", "gzip Foo.tar", out=[], err=[],
      sh=["[ ! -e Foo.tar -a -f Foo.tar.gz ]", "gzip -t Foo.tar.gz", '[ "$(zcat Foo.tar.gz | wc -c)" = 10240 ]']),
    R("C-Step02-253", "ls -l Foo.tar.gz", out_re=[ls_row("-rw-r--r--", "Foo.tar.gz", links="1")],
      py=[lambda r: int(r.lines[0].split()[4]) < 10240]),
    R("C-Step02-254", "tar -c -v -f Foo.tar Foo/*", pre=["rm -f Foo.tar Foo.tar.gz", "tar cvf ref.tar Foo/* >/dev/null"],
      out_set=STAR_MEMBERS, err=[], sh=["cmp Foo.tar ref.tar"]),
    R("C-Step02-255", "tar --create --verbose --file=Foo.tar Foo/*", pre=["rm -f Foo.tar"],
      out_set=STAR_MEMBERS, err=[], sh=["cmp Foo.tar ref.tar"]),
    R("C-Step02-256", "tar cvzf Foo.tgz Foo", out_set=FOO_MEMBERS, err=[],
      sh=['[ "$(tar tzf Foo.tgz | sort)" = "$(printf "Foo/\\nFoo/a\\nFoo/b\\nFoo/c\\nFoo/d/\\nFoo/d/e")" ]']),
    R("C-Step02-257", "ls -l Foo.tgz", out_re=[ls_row("-rw-r--r--", "Foo.tgz", links="1")],
      py=[lambda r: 100 < int(r.lines[0].split()[4]) < 1000]),
    R("C-Step02-258", "tar xvf Foo.tgz", pre=["cd ~/sandbox/untgz"], pre_sh=["[ ! -e Foo ]"],
      out_set=FOO_MEMBERS, err=[], sh=["test -f Foo/a -a -f Foo/b -a -f Foo/c -a -f Foo/d/e"]),
    # ---- the Try it, from ~/practice/scratch
    R("C-Step02-259", "cd ~/practice", pre=["cd ~/practice/scratch"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice" ]']),
    R("C-Step02-260", "python3 -m zipfile -l Foo.zip", pre=["zip -qr Foo Foo"],
      out_re=[r"File Name\s+Modified\s+Size", r"^Foo/d/e\s"], err=[]),
    R("C-Step02-261", "cd ~/practice", out=[], err=[], sh=['[ "$PWD" = "$HOME/practice" ]']),
    R("C-Step02-262", "zip -r Foo Foo", pre=["rm -f Foo.zip"],
      out_set=["  adding: %s (stored 0%%)" % m for m in TRAIL_MEMBERS], err=[], sh=["[ -f Foo.zip ]"]),
    R("C-Step02-263", "unzip -l Foo.zip",
      out_re=[r"^Archive:  Foo\.zip$", r"^ +0 +\S+ +\S+ +Foo/d/e$", r" 9 files$"], err=[]),
    R("C-Step02-264", "unzip -l Foo.zip", out_re=[r"Foo/d/e$"], err=[]),
    R("C-Step02-265", "tar cvf Foo.tar Foo/*",
      out_set=["Foo/a", "Foo/b", "Foo/c", "Foo/d/", "Foo/d/e", "Foo/Bar/", "Foo/Xyzzy/", "Foo/Xyzzy/Something/"], err=[],
      sh=["[ -f Foo.tar ]"]),
    R("C-Step02-266", "tar tf Foo.tar",
      out_set=["Foo/a", "Foo/b", "Foo/c", "Foo/d/", "Foo/d/e", "Foo/Bar/", "Foo/Xyzzy/", "Foo/Xyzzy/Something/"], err=[],
      sh=["[ ! -e elsewhere ]"]),
    R("C-Step02-267", "tar -c -v -f Foo2.tar Foo/*",
      out_set=["Foo/a", "Foo/b", "Foo/c", "Foo/d/", "Foo/d/e", "Foo/Bar/", "Foo/Xyzzy/", "Foo/Xyzzy/Something/"], err=[],
      sh=["[ -f Foo2.tar ]"]),
    R("C-Step02-268", "cmp Foo.tar Foo2.tar", out=[], err=[]),
    R("C-Step02-269", "tar cvzf Foo.tgz Foo", out_set=TRAIL_MEMBERS[:6] + TRAIL_MEMBERS[6:], err=[], sh=["[ -f Foo.tgz ]"]),
    R("C-Step02-270", "gzip -t Foo.tgz", out=[], err=[]),
    R("C-Step02-271", "mkdir elsewhere", out=[], err=[], sh=["[ -d elsewhere ]"]),
    R("C-Step02-272", "cd elsewhere", out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/elsewhere" ]']),
    R("C-Step02-273", "tar xvf ../Foo.tgz", out_set=TRAIL_MEMBERS, err=[], sh=["test -f Foo/d/e", "diff -r ../Foo Foo"]),
    R("C-Step02-274", "cd ..", out=[], err=[], sh=['[ "$PWD" = "$HOME/practice" ]']),
    R("C-Step02-275", "diff -r Foo elsewhere/Foo", out=[], err=[],
      sh=["tar tf Foo.tar | grep -qx Foo/d/e", "cmp Foo.tar Foo2.tar", "gzip -t Foo.tgz"]),
    R("C-Step02-276", "tar --create --verbose --file=Foo3.tar Foo/*; cmp Foo.tar Foo3.tar",
      out_set=["Foo/a", "Foo/b", "Foo/c", "Foo/d/", "Foo/d/e", "Foo/Bar/", "Foo/Xyzzy/", "Foo/Xyzzy/Something/"], err=[]),
], cwd="~/practice/scratch")

SCENARIOS = [archives]
