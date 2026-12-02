"""cron (Step10.md, rows 047-054): crontab -e with a real editor program, a sample file, and
`sudo crontab -e -u otheruser` on a real terminal in vi, for a second real account."""
import time

from engine import R, K, Scenario
from _h import STRICT

AWK = ("awk '{print \"minute=\" $1, \"hour=\" $2, \"dom=\" $3, \"mon=\" $4, \"dow=\" $5}'")
SAMPLE = r"printf '# m h  dom mon dow   command\n0 5 * * 1 tar -zcf /var/backups/home.tgz /home/\n' > sample.cron"


def edit_other(k):
    """sudo crontab -e -u otheruser in vi: add a line at the end, save."""
    k.side.exec("sudo crontab -r -u otheruser 2>/dev/null; true", track=False)
    k.check(k.side.sh("! sudo crontab -l -u otheruser >/dev/null 2>&1") == 0, "otheruser starts without a crontab")
    k.type("export EDITOR=vi")
    k.type("sudo crontab -e -u otheruser")
    k.check_screen(r"# Edit this file to introduce tasks to be run by cron\.", "vi opens the crontab with the book's comment block", timeout=15)
    time.sleep(1.0)                    # vi has drawn the file; wait for its terminal start-up to end
    k.key("G")
    time.sleep(0.3)
    k.key("o")
    time.sleep(0.3)
    k.type("0 5 * * 1 /bin/true", enter=False)
    time.sleep(0.3)
    k.check_screen(r"^0 5 \* \* 1 /bin/true", "the new line is on the vi screen")
    k.key("Escape")
    time.sleep(0.3)
    k.type(":wq")
    k.check_screen(r"crontab: installing new crontab", "crontab installs the edited file", timeout=15)
    k.wait(r"^learner@\S+:\S*\$$", 15)
    st = k.status()
    k.check(st == 0, "status %s" % st)
    k.check(k.side.sh("sudo crontab -l -u otheruser | grep -qx '0 5 \\* \\* 1 /bin/true'") == 0,
            "sudo crontab -l -u otheruser lists the new line")
    k.check(k.side.sh("test -s /var/spool/cron/crontabs/otheruser || sudo test -s /var/spool/cron/crontabs/otheruser") == 0,
            "the spool holds otheruser's crontab")
    k.check(k.side.sh("! crontab -l >/dev/null 2>&1") == 0, "the learner's own crontab is unchanged (none)")
    k.side.exec("sudo crontab -r -u otheruser", track=False)
    return {"observed": st}


cron = Scenario("admin/cron", "cron", [
    R("C-Step10-047", "crontab -e", pre=["export EDITOR=cat"],
      out_re=[r"^# Edit this file to introduce tasks to be run by cron\.$", r"^# m h  dom mon dow   command$"],
      err_re=[r"No modification made"],
      sh=["! crontab -l >/dev/null 2>&1", "crontab -l 2>&1 | grep -q 'no crontab for learner'"]),
    R("C-Step10-049", SAMPLE + "; grep -v '^#' sample.cron | " + AWK,
      out=["minute=0 hour=5 dom=* mon=* dow=1"], err=[], sh=["rm -f sample.cron"]),
    R("C-Step10-050", SAMPLE, out=[], err=[], sh=['[ "$(wc -l < sample.cron)" = 2 ]', "grep -qx '0 5 \\* \\* 1 tar -zcf /var/backups/home.tgz /home/' sample.cron"]),
    R("C-Step10-051", "grep -v '^#' sample.cron | " + AWK, out=["minute=0 hour=5 dom=* mon=* dow=1"], err=[]),
    R("C-Step10-052", "grep -v '^#' sample.cron | " + AWK, out=["minute=0 hour=5 dom=* mon=* dow=1"], err=[]),
    R("C-Step10-053", "printf '30 22 * * * /bin/true\\n' > sample.cron; grep -v '^#' sample.cron | " + AWK,
      out=["minute=30 hour=22 dom=* mon=* dow=*"], err=[]),
    K("C-Step10-054", "sudo crontab -e -u otheruser", edit_other),
], cwd="~/practice/admin/cron", prepare_as="priv", term_as="priv", term=(100, 30))

SCENARIOS = [cron]
