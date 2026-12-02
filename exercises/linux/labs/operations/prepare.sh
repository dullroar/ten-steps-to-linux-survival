#!/bin/bash
# Lesson entry point of the operations lab: prepare.sh --list | prepare.sh [LESSON].
# Runs as the learner in the practice root (~/practice). Safe to repeat.
# Reader command: lab prepare operations [LESSON]
#
# Lessons (the starting state each one gives):
#   decoy   ~/practice/vi-decoy (a copy of sleep) is running, started detached with 300 s to
#           live: a process whose name contains "vi" for the Step 8 `ps -A | grep vi | kill`
#           pipeline. Nothing else in the image has "vi" in its command name.
#   memhog  a disposable python3 process holds about 300 MB for 10 minutes, so that
#           `top -b -n 1 -o %MEM` has a clear largest process to put first.
# Stop either one with pkill (the lesson prints the command). Step 8 and 9 need no other lesson:
# `sleep 60 &`, `mkdir logs` and `man ls > ls.txt` start from a fresh `lab reset`.
set -eu
lesson=${1:-decoy}

case $lesson in
    --list)
        printf '%s\n' decoy memhog
        ;;
    decoy)
        pkill -x vi-decoy 2>/dev/null || true
        cp /bin/sleep ./vi-decoy
        setsid ./vi-decoy 300 </dev/null >/dev/null 2>&1 &
        sleep 0.3
        echo "prepared operations/decoy: vi-decoy is running as process $(pgrep -x vi-decoy | head -1) (stop it: pkill -x vi-decoy)"
        ;;
    memhog)
        pkill -f memhog-marker 2>/dev/null || true
        setsid python3 -c 'import time; marker = "memhog-marker"; x = b"a" * (300 << 20); time.sleep(600)' </dev/null >/dev/null 2>&1 &
        sleep 1
        echo "prepared operations/memhog: python3 holds 300 MB as process $(pgrep -f memhog-marker | head -1) (stop it: pkill -f memhog-marker)"
        ;;
    *)
        echo "prepare.sh: unknown lesson $lesson (try --list)" >&2
        exit 1
        ;;
esac
