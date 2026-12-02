#!/bin/bash
# Lesson prepare entry point: prepare.sh --list | prepare.sh [LESSON]. Runs as the learner in the practice root.
case ${1:-demo} in
    --list) echo demo ;;
    demo) mkdir -p selftest && echo "prepared fixture" > selftest/fixture.txt && echo "prepared selftest/demo" ;;
    *) echo "unknown lesson $1" >&2; exit 1 ;;
esac
