#!/bin/bash
# Replay entry point: replay.sh REPORT. Runs as root in the group's environment.
. /book/exercises/linux/env/lib.sh
report=$1
lab_report_init "$report"
n=0; fails=0
row() { # ID ASSERTIONS EXPECTED OBSERVED COMMAND DIAGNOSTIC  (status from $ok)
    n=$((n + 1))
    lab_report_row "$report" "$1" "$ok" "$2" "$3" "$4" "$5" "$6" selftest/dispatch "$n" ""
    [ "$ok" = pass ] || fails=$((fails + 1))
}
eq() { [ "$1" = "$2" ]; }
t() { if "$@" >/dev/null 2>&1; then ok=pass; else ok=fail; fi; }

t bash -c 'exec 3<>/dev/tcp/127.0.0.1/7077; echo hi >&3; read -t 2 -u 3 x; [ "$x" = hi ]'; row ST-service-001 1 0 0 "echo service answers" ""
t test "$(cat /opt/lab/selftest/built.txt)" = built-at-image-time; row ST-build-001 1 0 0 "build.sh output" ""
t bash -c '! command -v traceroute && command -v figlet'; row ST-layer-001 2 0 0 "layer packages" ""
t lab_learner bash -c 'cd "$LAB_PRACTICE" && bash /book/exercises/linux/env/selftest/labs/selftest/prepare.sh demo && grep -q "prepared fixture" selftest/fixture.txt'; row ST-prepare-001 2 0 0 "prepare.sh demo" ""
out=$(lab_learner cat /etc/shadow 2>&1); rc=$?
case $out in *"Permission denied"*) ok=pass ;; *) ok=fail ;; esac; row ST-denied-001 2 1 "$rc" "cat /etc/shadow" "Permission denied"
t cat /etc/shadow; row ST-root-001 1 0 0 "root reads shadow" ""
t eq "$(lab_learner_priv sudo -n id -un 2>&1)" root; row ST-sudoers-001 1 0 0 "sudo -n id" ""
out=$(lab_learner_priv sudo -n ls 2>&1); rc=$?
case $out in *"a password is required"*|*"not allowed"*|*"may not run"*) ok=pass ;; *) ok=fail ;; esac; row ST-sudoers-002 1 1 "$rc" "sudo -n ls" "sudo refused"
t bash -c '[ "$(stat -c %d /mnt/selftest-disk)" != "$(stat -c %d /home)" ]'; row ST-tmpfs-001 1 0 0 "separate device" ""
t grep -qx '0	2147483647' /proc/sys/net/ipv4/ping_group_range; row ST-sysctl-001 1 0 0 "ping_group_range" ""
t python3 -c 'import urllib.request as u; assert b"hello from the peer" in u.urlopen("http://selftest-web:8080/index.txt", timeout=5).read()'; row ST-peer-001 1 0 0 "fetch from peer by alias" ""
t bash -c '! timeout 5 bash -c "exec 3<>/dev/tcp/1.1.1.1/53"'; row ST-egress-001 1 0 0 "no external egress" ""
t eq "$(lab_learner id -un)$(lab_learner grep CapEff /proc/self/status)" "learnerCapEff:	0000000000000000"; row ST-strict-001 2 0 0 "strict learner has no caps" ""
[ $fails = 0 ]
