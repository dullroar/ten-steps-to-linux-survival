#!/bin/bash
# Run me when: you change samples/setup or workspace.sh.
# Checks fixtures, totals, containment, sentinel safety and reset, twice,
# under a temporary home and a path with spaces, from another directory.

set -u
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
ws=$here/workspace.sh
fail=0
check() { # description, command...
    local d=$1; shift
    if "$@"; then echo "ok   $d"; else echo "FAIL $d"; fail=1; fi
}
total() { awk '{s += $NF} END {print s}' "$1"; }

tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
home="$tmp/my home"
mkdir -p "$home" "$tmp/elsewhere"
echo keep > "$home/.bashrc"
echo keep > "$home/Invoices-sentinel"
mkdir -p "$home/Invoices"; echo keep > "$home/Invoices/mine"
cd "$tmp/elsewhere" || exit 1
export HOME="$home"
unset PRACTICE_ROOT

before=$(cd "$home" && find . -path ./practice -prune -o -print | sort | xargs -d '\n' cat 2>/dev/null | cksum)

for pass in 1 2; do
    root="$tmp/with space/practice $pass"
    mkdir -p "$tmp/with space"
    check "pass $pass start" bash "$ws" start "$root" >/dev/null
    check "pass $pass Foo tree" test -f "$root/Foo/a" -a -f "$root/Foo/b" -a -f "$root/Foo/c" -a -f "$root/Foo/d/e"
    check "pass $pass truck rows" test "$(wc -l < "$root/Invoices/ElevatorTrucks")" = 5
    check "pass $pass repeated rows" test "$(grep -c 'Truck   tires   400' "$root/Invoices/ElevatorTrucks")" = 3
    check "pass $pass truck total" test "$(total "$root/Invoices/ElevatorTrucks")" = 1500
    check "pass $pass combine total" test "$(total "$root/Invoices/FarmCombines")" = 4400
    check "pass $pass tractor total" test "$(total "$root/Invoices/FarmTractors")" = 3300

    # restore repairs a damaged fixture and keeps the reader's own file
    echo mine > "$root/notes"
    rm "$root/Invoices/FarmCombines"; echo junk > "$root/Foo/a"
    check "pass $pass restore" bash "$ws" restore "$root" >/dev/null
    check "pass $pass restore fixed" test "$(total "$root/Invoices/FarmCombines")" = 4400
    check "pass $pass restore keeps notes" test -f "$root/notes"

    # reset removes the root and rebuilds it
    check "pass $pass reset" bash "$ws" reset "$root" >/dev/null
    check "pass $pass reset clears notes" test ! -e "$root/notes"
    check "pass $pass reset rebuilds" test "$(total "$root/Invoices/ElevatorTrucks")" = 1500
done

# Default root lives under HOME and nothing else in HOME changes.
check "default start" bash "$ws" start >/dev/null
check "default root" test -f "$home/practice/Invoices/FarmTractors"
check "default path" test "$(bash "$ws" path)" = "$home/practice"
after=$(cd "$home" && find . -path ./practice -prune -o -print | sort | xargs -d '\n' cat 2>/dev/null | cksum)
check "nothing written above the root" test "$before" = "$after"
check "sentinel intact" test "$(cat "$home/Invoices/mine")" = keep -a "$(cat "$home/.bashrc")" = keep
check "no stray Invoices files in home" test ! -e "$home/Invoices/FarmTractors"

# reset refuses a directory it did not create
mkdir -p "$tmp/foreign"; echo precious > "$tmp/foreign/data"
check "reset refuses foreign dir" bash -c '! bash "$0" reset "$1" 2>/dev/null' "$ws" "$tmp/foreign"
check "foreign dir intact" test "$(cat "$tmp/foreign/data")" = precious
check "start refuses foreign dir" bash -c '! bash "$0" start "$1" 2>/dev/null' "$ws" "$tmp/foreign"
check "bad command fails" bash -c '! bash "$0" bogus 2>/dev/null' "$ws"

if [ $fail = 0 ]; then echo "ALL PASS"; else echo "FAILURES"; fi
exit $fail
