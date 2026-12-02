"""The appendix: info and man keys, the grep chain, the && chain, and the installrdp build
(Appendices.md, rows 001-018)."""
import difflib
import re

from engine import R, T, K, Scenario
from _h import STRICT


def info_q(k):
    k.type("info")
    k.check_screen(r"Info|Menu|\* ", "info opens its first node", timeout=10)
    k.check_screen(r"Welcome to Info|Next:|Menu:|File: dir", "the info directory node is on the screen", timeout=10)
    k.key("q")
    k.wait(r"^learner@\S+:\S*\$$", 8)
    return {"observed": k.status()}


def man_man(k):
    k.type("man man")
    k.check_screen(r"man\(1\)", "the manual page header of man(1)", timeout=10)
    k.check_screen(r"man - an interface to the system reference manuals", "the NAME line of man(1)", timeout=10)
    k.key("q")
    k.wait(r"^learner@\S+:\S*\$$", 8)
    return {"observed": k.status()}


helpkeys = Scenario("admin/helpkeys", "etc", [
    K("C-Appendices-001", "info (then q)", info_q),
    K("C-Appendices-002", "man man (then q)", man_man),
], cwd="~/practice/admin/etc")

GREP = "grep '\\[' *.md | grep -v ']'"
markdown = Scenario("admin/markdown", "markdown", [
    R("C-Appendices-004", GREP, out=["one.md:See [Important System", 'two.md:if [ $rc != 0 -a -n "$pdfinfo"'], err=[],
      sh=["! grep -h ']' one.md | grep -q 'Important'"]),
    R("C-Appendices-005", "python3 exercises/linux/verify.py appendix", pre=["cd /book"],
      out_re=[r"^ok +appendix/X-app-chain\b", r"^ok +appendix/X-app-grep-chain\b", r"^ok +appendix/X-app-script\b",
              r"1 of 1 groups passed"], sh=["cd -"]),
    R("C-Appendices-006", GREP + " | wc -l", out=["2"], err=[]),
], cwd="~/practice/admin/markdown")

chain = Scenario("admin/chain", "chain", [
    R("C-Appendices-007", "mkdir -p /tmp/foo/d && cd /tmp/foo && touch a b c d/e", pre=["rm -rf /tmp/foo"],
      out=[], err=[], sh=['[ "$PWD" = /tmp/foo ]', "[ -f a ] && [ -f b ] && [ -f c ] && [ -f d/e ]"]),
    R("C-Appendices-008", "ls", out_set=["a", "b", "c", "d"], err=[]),
    R("C-Appendices-009", "cd /tmp", out=[], err=[], sh=['[ "$PWD" = /tmp ]']),
    R("C-Appendices-010", "mkdir -p foo", out=[], err=[], sh=["[ -d /tmp/foo ]"]),
    R("C-Appendices-011", "cd foo", out=[], err=[], sh=['[ "$PWD" = /tmp/foo ]']),
    R("C-Appendices-012", "mkdir -p d", out=[], err=[], sh=["[ -d d ]"]),
    R("C-Appendices-013", "touch a b c d/e", out=[], err=[], sh=["[ -f a ] && [ -f b ] && [ -f c ] && [ -f d/e ]"]),
    R("C-Appendices-014", "ls", out_set=["a", "b", "c", "d"], err=[]),
    R("C-Appendices-015", "cd ~/practice/admin/chain && mkdir -p d && touch a b c d/e && ls",
      out_set=["a", "b", "c", "d"], err=[], sh=["rm -rf d a b c"]),
    R("C-Appendices-016", "cd nodir && touch x", out=[], diag=r"cd: nodir: No such file or directory",
      sh=["[ ! -e x ]", '[ "$PWD" = "$HOME/practice/admin/chain" ]', "[ -z \"$(ls)\" ]"]),
], cwd="~/practice/admin/chain", prepare_as="learner")


def book_script():
    """The lines of the install script that Appendices.md prints (the first fence after its caption)."""
    text = open("/book/Appendices.md").read()
    m = re.search(r"\\drcap\{A simple install script\}\n```bash\n(.*?)\n```", text, re.S)
    return m.group(1).split("\n")


def only_documented_differences(r):
    """The lab's script differs from the book's only in the git clone URL and the package list."""
    mine = open("/home/learner/practice/admin/installrdp/installrdp.orig").read().rstrip("\n").split("\n")
    diff = [d for d in difflib.unified_diff(book_script(), mine, lineterm="", n=0)
            if d[:1] in "+-" and d[:3] not in ("+++", "---")]
    removed = [d[1:] for d in diff if d[0] == "-"]
    added = [d[1:] for d in diff if d[0] == "+"]
    return (any(l.startswith("git clone git://github.com/FreeRDP") for l in removed)
            and "git clone /opt/lab/admin/FreeRDP.git" in added
            and any("libgstreamer0.10-dev" in l for l in removed)
            and "sudo apt-get -y install build-essential cmake libssl-dev libcunit1-dev" in added
            and len(added) == 2 and len(removed) >= 6)


LDCONF = "/usr/local/lib/freerdp\n/usr/local/lib64/freerdp\n/usr/local/lib\n"
installrdp = Scenario("admin/installrdp", "installrdp", [
    R("C-Appendices-017", "sudo bash ./installrdp", as_user="priv",
      pre=["cp installrdp installrdp.orig", "sudo rm -rf /root/FreeRDP /usr/local/bin/xfreerdp /usr/local/lib/freerdp /etc/ld.so.conf.d/freerdp.conf; sudo ldconfig"],
      pre_sh=["! command -v xfreerdp",
              # the original line, as the book printed it, fails for an ordinary user: the redirection is hers, not sudo's
              "bash -c 'sudo echo \"/usr/local/lib/freerdp\" > /etc/ld.so.conf.d/freerdp.conf' 2>&1 | grep -q 'Permission denied'",
              "[ ! -e /etc/ld.so.conf.d/freerdp.conf ]"],
      out_re=[r"^/usr/local/bin/xfreerdp$", r"^xfreerdp: FreeRDP stand-in 1\.1\.0 \(OpenSSL ", r"Install the project\.\.\.|Installing: /usr/local/bin/xfreerdp",
              r"Built target xfreerdp"],
      py=[only_documented_differences],
      sh=["sudo test -d /root/FreeRDP/.git", "dpkg -s libcunit1-dev | grep -q '^Status: install ok installed$'",
          "sudo test -x /root/FreeRDP/freerdp-tests",   # cmake found CUnit: the dependency the script installed was used
          '[ "$(cat /etc/ld.so.conf.d/freerdp.conf)" = "$(printf \'/usr/local/lib/freerdp\\n/usr/local/lib64/freerdp\\n/usr/local/lib\')" ]',
          "ldconfig -p | grep -q 'libfreerdp.so.1 .*/usr/local/lib/freerdp/libfreerdp.so.1'",
          "ldd /usr/local/bin/xfreerdp | grep -q 'libfreerdp.so.1 => /usr/local/lib/freerdp/libfreerdp.so.1'",
          "xfreerdp --version | grep -q '^xfreerdp: FreeRDP stand-in 1.1.0 ('",
          # without the ldconfig entry the program cannot start: the installed library is what makes it run
          "sudo mv /etc/ld.so.conf.d/freerdp.conf /tmp/freerdp.conf.off && sudo ldconfig && ! xfreerdp --version 2>&1 | grep -q stand-in",
          "xfreerdp --version 2>&1 | grep -q 'libfreerdp.so.1: cannot open shared object file'",
          "sudo mv /tmp/freerdp.conf.off /etc/ld.so.conf.d/freerdp.conf && sudo ldconfig && xfreerdp --version >/dev/null"]),
    R("C-Appendices-019", "git clone /opt/lab/admin/FreeRDP.git clone-demo; sudo apt-get -y install build-essential cmake libssl-dev libcunit1-dev",
      as_user="priv", out_re=[r"build-essential is already the newest version", r"libcunit1-dev is already the newest version",
                              r"0 upgraded, 0 newly installed"],
      err_re=[r"Cloning into 'clone-demo'"], sh=["[ -f clone-demo/CMakeLists.txt ]", "[ -d clone-demo/.git ]", "rm -rf clone-demo"]),
    R("C-Appendices-018", "sed -i 's/ libcunit1-dev//' installrdp; sudo bash ./installrdp", as_user="priv",
      pre_sh=["grep -q 'install build-essential cmake libssl-dev libcunit1-dev$' installrdp"],
      out_re=[r"build-essential is already the newest version", r"^/usr/local/bin/xfreerdp$",
              r"^xfreerdp: FreeRDP stand-in 1\.1\.0 \(OpenSSL "],
      out_not=["libcunit1-dev"],
      err_re=[r"destination path 'FreeRDP' already exists"],
      sh=["grep -q 'install build-essential cmake libssl-dev$' installrdp", "! grep -q libcunit1-dev installrdp"]),
], cwd="~/practice/admin/installrdp", prepare_as="priv", user="priv")

SCENARIOS = [helpkeys, markdown, chain, installrdp]
