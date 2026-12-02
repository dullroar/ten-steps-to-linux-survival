#!/bin/bash
# Host-side replay of the machine rows: run by docker.sh on the host. See CONTRACT.md.
set -u
D=$LAB_DOCKER_SH; G=$LAB_GROUP; N=$LAB_MACHINE
seq=0
row() { # ID STATUS ASSERTIONS EXPECTED OBSERVED COMMAND DIAGNOSTIC
    seq=$((seq + 1))
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\tselftest/machine\t%s\t\n' "$1" "$2" "$3" "$4" "$5" "$6" "$7" "$seq" >> "$LAB_HOST_REPORT"
}
fail=0
check() { if "$@"; then return 0; else fail=1; return 1; fi; }
b1=$("$D" machine exec "$G" "$N" -- cat /run/booted)
"$D" machine exec "$G" "$N" -- bash -c 'echo runtime > /run/marker; echo tmp > /tmp/marker'
"$D" machine exec "$G" "$N" -- id -un | grep -qx learner && ok1=pass || ok1=fail
row ST-machine-001 "$ok1" 2 0 0 "id -un" ""
# reboot ends the session and the machine comes back by itself
"$D" machine exec "$G" "$N" -- sudo -n /book/exercises/linux/env/selftest/labs/selftest/machines/box/reboot; rc=$?
"$D" machine wait "$G" "$N" boots 2 60 && "$D" machine wait "$G" "$N" ready 60 && ok=pass || ok=fail
b2=$("$D" machine exec "$G" "$N" -- cat /run/booted)
[ "$b1" = 1 ] && [ "$b2" = 2 ] || ok=fail
row ST-machine-002 "$ok" 4 0 "$rc" "sudo reboot" ""
"$D" machine exec "$G" "$N" -- bash -c 'test ! -e /run/marker && test ! -e /tmp/marker' && ok=pass || ok=fail
row ST-machine-003 "$ok" 2 0 0 "test runtime state is gone" ""
"$D" machine exec "$G" "$N" -- bash -c 'grep -qx "boot 1" /var/lib/selftest/persist && grep -qx "boot 2" /var/lib/selftest/persist' && ok=pass || ok=fail
row ST-machine-004 "$ok" 2 0 0 "test persistent state survived" ""
# halt stops the machine and it stays stopped
"$D" machine exec "$G" "$N" -- sudo -n /book/exercises/linux/env/selftest/labs/selftest/machines/box/halt; rc=$?
"$D" machine wait "$G" "$N" state exited 60 && ok=pass || ok=fail
sleep 4
st=$("$D" machine status "$G" "$N")
[ "$(echo "$st")" = "state exited boots 2 exit-code 130" ] || ok=fail
"$D" machine shell "$G" "$N" </dev/null >/dev/null 2>&1 && ok=fail
row ST-machine-005 "$ok" 3 0 "$rc" "sudo halt" ""
exit $fail
