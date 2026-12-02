#!/bin/bash
# Run me when: never by hand. This is the image ENTRYPOINT; docker.sh passes the mode.
#
# Usage: entry.sh shell | run -- CMD... | session [-- CMD...] | check GROUP
#                 | peer GROUP NAME | verify GROUP|all | results GROUP|all REPORT
#
# Runs as root in the container with a minimal capability set. It starts the
# services of the named groups, seeds the practice root, drops to the learner
# (or stays root for LAB_AS=root) and runs the command. Environment from docker.sh:
#   LAB_KIND    learner (default) or rootenv (sudo works, lab sudoers installed)
#   LAB_AS      learner (default) or root
#   LAB_GROUPS  space-separated groups whose services start here
#   LAB_RUN_TIMEOUT  seconds for non-interactive commands (default 300)
set -u
. /book/exercises/linux/env/lib.sh

mode=${1:-shell}; shift || true
LAB_KIND=${LAB_KIND:-learner}
LAB_AS=${LAB_AS:-learner}
LAB_GROUPS=${LAB_GROUPS:-}
[ "$LAB_KIND" = rootenv ] && export LAB_STRICT=0 || export LAB_STRICT=1
export LAB_KIND LAB_AS

if [ "$(id -u)" != 0 ]; then
    # Started without the launcher (no root, no capabilities): plain learner shell.
    bash /book/exercises/linux/workspace.sh start >/dev/null
    cd "$HOME/practice" && exec bash -l
fi

mkdir -p "$LAB_RUN" "$LAB_LOG" "$LAB_REPORT_DIR"
# The container's own name must resolve (sudo and others warn otherwise).
grep -qw "$(hostname)" /etc/hosts 2>/dev/null || echo "127.0.1.1 $(hostname)" >> /etc/hosts 2>/dev/null

# shellcheck disable=SC2206
groups=($LAB_GROUPS)
for g in "${groups[@]}"; do
    [ -d "$LAB_LABS/$g" ] || { echo "FAIL [$g] no lab directory $LAB_LABS/$g" >&2; exit 66; }
done

# Run in the foreground; the entry survives Ctrl-C and cleans up afterwards.
trap : INT

prepare() {
    if [ "$LAB_KIND" = rootenv ]; then lab_rootenv_setup "${groups[@]}" || return 1; fi
    lab_practice_start
}
user_exec() { # CMD...  run as LAB_AS in the practice root
    # cd after the switch of user: root has no DAC_OVERRIDE in the learner environment
    if [ "$LAB_AS" = root ]; then
        LAB_STRICT=0 lab_as root bash -c 'cd "$0" && exec "$@"' "$LAB_PRACTICE" "$@"
    else
        lab_as learner bash -c 'cd "$0" && exec "$@"' "$LAB_PRACTICE" "$@"
    fi
}
finish() { # RC  stop services, merge the stop status into RC
    local rc=$1
    if ! lab_services_stop; then [ "$rc" = 0 ] && rc=70; fi
    exit "$rc"
}

case $mode in
    shell)
        lab_services_start "${groups[@]}" || { lab_services_stop; exit 70; }
        prepare || { lab_services_stop; exit 70; }
        user_exec bash -l
        finish $?
        ;;
    run)
        [ "${1:-}" = -- ] && shift
        lab_services_start "${groups[@]}" || { lab_services_stop; exit 70; }
        prepare || { lab_services_stop; exit 70; }
        user_exec timeout --kill-after=5 "${LAB_RUN_TIMEOUT:-300}" "$@"
        finish $?
        ;;
    session)
        # Enter a machine that its own init already boots (docker exec).
        [ "${1:-}" = -- ] && shift
        prepare || exit 70
        if [ $# -gt 0 ]; then user_exec timeout --kill-after=5 "${LAB_RUN_TIMEOUT:-300}" "$@"; else user_exec bash -l; fi
        exit $?
        ;;
    peer)
        g=${1:?group}; n=${2:?peer}
        d=$LAB_LABS/$g/peers/$n
        [ -d "$d" ] || { echo "FAIL [$g] no peer $n" >&2; exit 66; }
        export LAB_GROUP=$g LAB_PEER=$n LAB_SERVICE_DIR="$LAB_RUN/$g/$n"
        mkdir -p "$LAB_SERVICE_DIR"
        t=30; [ -f "$d/ready-timeout" ] && t=$(tr -dc '0-9' < "$d/ready-timeout")
        stop_peer() { lab_hook 20 "$g-$n" "$d/stop" || { lab_log "peer $g/$n: stop failed"; exit 70; }; exit 0; }
        trap stop_peer TERM
        lab_hook 60 "$g-$n" "$d/start" || { lab_log "peer $g/$n: start failed"; cat "$LAB_LOG/$g-$n.log" >&2; exit 70; }
        end=$((SECONDS + t))
        until lab_hook 10 "$g-$n" "$d/ready"; do
            [ $SECONDS -ge $end ] && { lab_log "peer $g/$n: not ready after ${t}s"; cat "$LAB_LOG/$g-$n.log" >&2; exit 70; }
            sleep 0.25
        done
        touch "$LAB_RUN/peer.ready"
        while :; do sleep 1 & wait $!; done
        ;;
    verify)
        # Legacy verifier groups in the image: verify GROUP | verify all
        if [ "${1:-}" = all ]; then
            lab_pty "python3 -I $LAB_BOOK/exercises/linux/verify.py --all"
        else
            lg=$(lab_legacy_groups "${1:?group}")
            [ -n "$lg" ] || { echo "no legacy case group for $1"; exit 0; }
            # shellcheck disable=SC2086
            lab_pty "python3 -I $LAB_BOOK/exercises/linux/verify.py $lg"
        fi
        exit $?
        ;;
    results)
        lab_learner python3 -I "$LAB_BOOK/exercises/linux/coverage/check.py" results "${1:?group}" "${2:?report}"
        exit $?
        ;;
    check)
        g=${1:?group}
        export LAB_GROUP=$g
        d=$LAB_LABS/$g
        rc=0
        if [ ! -f "$d/replay.sh" ]; then
            echo "FAIL [$g] no replay entry point $d/replay.sh: the lab is missing or incomplete" >&2
            exit 1
        fi
        report=$LAB_REPORT_DIR/$g.tsv
        rm -f "$report"
        lab_services_start "$g" || { echo "FAIL [$g] services did not start" >&2; lab_services_stop; exit 1; }
        if prepare; then
            export LAB_REPORT=$report
            ( cd / && timeout --kill-after=10 "${LAB_REPLAY_TIMEOUT:-1500}" bash "$d/replay.sh" "$report" ) || {
                echo "FAIL [$g] replay.sh exited $?" >&2; rc=1; }
        else
            echo "FAIL [$g] could not prepare the environment" >&2; rc=1
        fi
        lab_services_stop || { echo "FAIL [$g] service teardown failed" >&2; rc=1; }
        if [ ! -s "$report" ]; then echo "FAIL [$g] replay wrote no report $report" >&2; rc=1; fi
        lg=$(lab_legacy_groups "$g")
        if [ -n "$lg" ]; then
            echo "== legacy verifier groups: $lg"
            # shellcheck disable=SC2086
            lab_pty "python3 -I $LAB_BOOK/exercises/linux/verify.py $lg" || { echo "FAIL [$g] legacy verifier" >&2; rc=1; }
        fi
        exit $rc
        ;;
    *)
        echo "entry.sh: unknown mode $mode" >&2
        exit 64
        ;;
esac
