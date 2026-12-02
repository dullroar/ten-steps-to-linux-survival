"""Package management (Step10.md, rows 012-019): real apt-get and dpkg against the local file:
repository, on a real terminal, as the learner with sudo (the root exercise environment).
traceroute is absent from this environment's image until the printed install runs."""
from engine import T, Scenario
from _h import STRICT

NOCHANGE = "dpkg -l | md5sum"
SUMMARY0 = r"^0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded\.$"
YES = [(r"Do you want to continue\? \[Y/n\]", "Y")]

packages = Scenario("admin/packages", "packages", [
    T("C-Step10-012", "sudo apt-get update",
      pre_sh=["sudo " + STRICT + " apt-get update 2>&1 | grep -q 'Permission denied'"],   # the learner alone cannot
      out_re=[r"^Get:\d+ file:/opt/lab/admin/repo \./ Packages", r"^Reading package lists\.\.\. Done$"],
      out_not=["E:", "Err:"],
      sh=["ls /var/lib/apt/lists | grep -q Packages"]),
    T("C-Step10-013", "sudo apt-get dist-upgrade",
      pre=[NOCHANGE + " > /tmp/admin-dpkg.0"],
      out_re=[r"^Reading package lists\.\.\. Done$", r"^Calculating upgrade\.\.\. Done$", SUMMARY0],
      sh=['[ "$(' + NOCHANGE + ')" = "$(cat /tmp/admin-dpkg.0)" ]']),
    T("C-Step10-014", "sudo apt-get upgrade",
      out_re=[r"^Calculating upgrade\.\.\. Done$", SUMMARY0],
      sh=['[ "$(' + NOCHANGE + ')" = "$(cat /tmp/admin-dpkg.0)" ]']),
    T("C-Step10-015", "sudo apt-get --simulate dist-upgrade; sudo apt-get --simulate upgrade",
      out_re=[r"^Calculating upgrade\.\.\. Done$", SUMMARY0],
      py=[lambda r: len([l for l in r.lines if l.startswith("0 upgraded, 0 newly installed")]) == 2,
          lambda r: len([l for l in r.lines if l.startswith("Reading package lists... Done")]) == 2],
      sh=['[ "$(' + NOCHANGE + ')" = "$(cat /tmp/admin-dpkg.0)" ]']),
    T("C-Step10-016", "sudo apt-get install traceroute",
      pre_sh=["! command -v traceroute", "! dpkg -s traceroute >/dev/null 2>&1", "! ls /usr/bin/traceroute /usr/sbin/traceroute 2>/dev/null"],
      out_re=[r"^The following NEW packages will be installed:$", r"^  traceroute$",
              r"^0 upgraded, 1 newly installed, 0 to remove and 0 not upgraded\.$",
              r"^Selecting previously unselected package traceroute\.$", r"^Setting up traceroute \(",
              r"update-alternatives: using /usr/bin/traceroute\.db to provide /usr/bin/traceroute"],
      sh=["dpkg -s traceroute | grep -q '^Status: install ok installed$'", "command -v traceroute >/dev/null",
          "traceroute --version 2>&1 | grep -q 'Modern traceroute for Linux'",
          "traceroute -n -m 1 -q 1 127.0.0.1 2>&1 | grep -q '^ 1  127.0.0.1'"]),
    T("C-Step10-017", "sudo apt-get remove traceroute", answer=YES,
      pre_sh=["dpkg -s traceroute | grep -q '^Status: install ok installed$'"],
      out_re=[r"^The following packages will be REMOVED:$", r"^  traceroute$", r"^Removing traceroute \("],
      sh=["! command -v traceroute", "[ ! -e /usr/bin/traceroute ]",
          "! dpkg -s traceroute 2>/dev/null | grep -q '^Status: install ok installed$'"]),
    T("C-Step10-018", "sudo apt-get purge traceroute", answer=YES,
      pre=["sudo apt-get install -y traceroute >/dev/null 2>&1"],
      pre_sh=["dpkg -s traceroute | grep -q '^Status: install ok installed$'", "command -v traceroute >/dev/null"],
      out_re=[r"^The following packages will be REMOVED:$", r"^  traceroute\*?$", r"^Removing traceroute \("],
      sh=["! command -v traceroute", "! dpkg -s traceroute >/dev/null 2>&1"]),
    T("C-Step10-019", "sudo dpkg -i somesoftware.deb",
      pre_sh=["[ -f somesoftware.deb ]", "! dpkg -s somesoftware >/dev/null 2>&1",
              "! sudo " + STRICT + " dpkg -i somesoftware.deb 2>&1 | grep -q 'Setting up'",
              "sudo " + STRICT + " dpkg -i somesoftware.deb 2>&1 | grep -qi 'error'"],
      out_re=[r"^Selecting previously unselected package somesoftware\.$", r"^Unpacking somesoftware \(1\.0\)",
              r"^Setting up somesoftware \(1\.0\)"],
      sh=["dpkg -s somesoftware | grep -q '^Status: install ok installed$'",
          '[ "$(/usr/local/bin/somesoftware)" = "somesoftware 1.0" ]', '[ "$(somesoftware)" = "somesoftware 1.0" ]',
          "dpkg -S /usr/local/bin/somesoftware | grep -q '^somesoftware: '"]),
], prepare_as="priv", term_as="priv", term=(180, 50), user="priv", cwd="~/practice/admin/packages")

SCENARIOS = [packages]
