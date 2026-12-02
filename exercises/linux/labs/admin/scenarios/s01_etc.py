"""/etc, init scripts and which (Step10.md, rows 001-025). Strict learner, except the root rows of the service."""
from engine import R, K, Scenario
from _h import STRICT


def man_hosts(k):
    k.type("man 5 hosts")
    k.check_screen(r"hosts\(5\)", "the manual page header of hosts(5)")
    k.check_screen(r"hosts - static table lookup for hostnames", "the NAME line of hosts(5)")
    k.key("q")
    k.wait(r"^learner@\S+:\S*\$$", 8)
    return {"observed": k.status()}


etc = Scenario("admin/etc", "etc", [
    R("C-Step10-001", "ls /etc",
      out_re=[r"^group$", r"^hosts$", r"^passwd$", r"^fstab$", r"^init\.d$"], err=[]),
    R("C-Step10-002", "ls /etc | grep -x group; ls /etc | grep -x hosts", out=["group", "hosts"], err=[]),
    R("C-Step10-003", "ls /etc | grep -x group", out=["group"], err=[]),
    R("C-Step10-004", "ls /etc | grep -x hosts", out=["hosts"], err=[]),
    R("C-Step10-005", "ls /etc | grep -x group; ls /etc | grep -x hosts", out=["group", "hosts"],
      sh=["ls /etc | grep -qx group", "ls /etc | grep -qx hosts"]),
    R("C-Step10-006", "ls -d /etc/h*", out_re=[r"^/etc/hosts$"],
      py=[lambda r: all(l.startswith("/etc/h") for l in r.lines), lambda r: len(r.lines) >= 1]),
    K("C-Step10-007", "man 5 hosts", man_hosts),
], cwd="~/practice/admin/etc")

services = Scenario("admin/services", "services", [
    R("C-Step10-008", "ls /etc/init.d", out_re=[r"^samba$", r"^smbd$", r"^nmbd$", r"^cron$"], err=[]),
    R("C-Step10-009", "/etc/init.d/samba stop", as_user="root",
      pre=["cat /run/samba/smbd.pid > /tmp/admin-smbd.pid.0; cat /run/samba/nmbd.pid > /tmp/admin-nmbd.pid.0"],
      pre_sh=["pgrep -x smbd >/dev/null", "pgrep -x nmbd >/dev/null",
              "ss -ltn | grep -q '127.0.0.1:445'"],
      out_re=[r"^\[ ok \] Stopping Samba daemons: nmbd smbd\.$"], err=[],
      sh=["! pgrep -x smbd", "! pgrep -x nmbd", "! /etc/init.d/samba status >/dev/null 2>&1",
          "! ss -ltn | grep -q '127.0.0.1:445'"]),
    R("C-Step10-010", "/etc/init.d/samba start", as_user="root",
      out_re=[r"^\[ ok \] Starting Samba daemons: nmbd smbd\.$"], err=[],
      sh=["pgrep -x smbd >/dev/null", "pgrep -x nmbd >/dev/null",
          '[ "$(cat /run/samba/smbd.pid)" != "$(cat /tmp/admin-smbd.pid.0)" ]',
          '[ "$(cat /run/samba/nmbd.pid)" != "$(cat /tmp/admin-nmbd.pid.0)" ]',
          'grep -q "^smbd$" /proc/$(cat /run/samba/smbd.pid)/comm', 'grep -q "^nmbd$" /proc/$(cat /run/samba/nmbd.pid)/comm',
          "ss -ltn | grep -q '127.0.0.1:445'", "/etc/init.d/samba status >/dev/null"]),
    R("C-Step10-011", "/etc/init.d/samba restart", as_user="root",
      pre=["cat /run/samba/smbd.pid > /tmp/admin-smbd.pid.1; cat /run/samba/nmbd.pid > /tmp/admin-nmbd.pid.1"],
      out_re=[r"^\[ ok \] Stopping Samba daemons: nmbd smbd\.$", r"^\[ ok \] Starting Samba daemons: nmbd smbd\.$"], err=[],
      sh=["pgrep -x smbd >/dev/null", "pgrep -x nmbd >/dev/null",
          '[ "$(cat /run/samba/smbd.pid)" != "$(cat /tmp/admin-smbd.pid.1)" ]',
          '[ "$(cat /run/samba/nmbd.pid)" != "$(cat /tmp/admin-nmbd.pid.1)" ]',
          "/etc/init.d/samba status >/dev/null", "ss -ltn | grep -q '127.0.0.1:445'"]),
], cwd="~/practice", prepare_as="priv", root_cwd="/root")

which = Scenario("admin/which", "which", [
    R("C-Step10-020", "which curl", out=["/usr/bin/curl"], err=[]),
    R("C-Step10-021", "which sh; which no-such-command-here; echo $?", out_re=[r"^/(usr/)?bin/sh$", r"^1$"], err=[]),
    R("C-Step10-022", "which sh", out_re=[r"^/(usr/)?bin/sh$"], err=[]),
    R("C-Step10-023", "which no-such-command-here; echo $?", out=["1"], err=[]),
    R("C-Step10-024", "which sh; which no-such-command-here; echo $?",
      out_re=[r"\A/(usr/)?bin/sh\n1\n\Z"], err=[]),
    R("C-Step10-025", "which -a ls", out_re=[r"^/(usr/)?bin/ls$"], err=[],
      py=[lambda r: all(l.startswith("/") and l.endswith("/ls") for l in r.lines)]),
], cwd="~/practice/admin/which")

SCENARIOS = [etc, services, which]
