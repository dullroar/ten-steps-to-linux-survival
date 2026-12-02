#!/bin/bash
# Lesson entry point of the files lab. Run me when: you want the fixtures of one lesson.
#
#   prepare.sh --list      the lessons, one per line
#   prepare.sh [LESSON]    seed the lesson, as you, in the practice root (default: orientation)
#
# The reader runs it as `lab prepare files LESSON` (after `lab reset` for a fresh start).
# The replay runs the same script. Safe to repeat: every directory it owns is rebuilt.
# Fixtures that stand for the book's "~" prompt go in ~/sandbox/NAME, so that the
# practice root itself keeps the Foo and Invoices of a fresh `lab reset`.
set -eu
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
practice=${LAB_PRACTICE:-$HOME/practice}
sandbox=$HOME/sandbox

LESSONS="orientation listing parameters"

fresh() { rm -rf -- "$sandbox/$1"; mkdir -p -- "$sandbox/$1"; }

lesson_orientation() { :; }   # a fresh practice root is all it needs
lesson_listing() { :; }

lesson_parameters() {
    # 021-032: `rm --recursive --force *`, `tar xvf backup.tar`, `ls --recursive ...`
    fresh rm-demo
    ( cd "$sandbox/rm-demo" && touch x y && mkdir sub && touch sub/z )
    fresh untar
    ( cd "$practice" && tar cf "$sandbox/untar/backup.tar" Foo )
    fresh lsdemo
    ( cd "$sandbox/lsdemo" && touch a b c 'x~' && mkdir d && touch d/e )
}

case ${1:-orientation} in
    --list) for l in $LESSONS; do echo "$l"; done ;;
    *)
        for l in $LESSONS; do
            if [ "$l" = "${1:-orientation}" ]; then "lesson_$l"; echo "prepared files/$l"; exit 0; fi
        done
        echo "prepare.sh: unknown lesson ${1}; try --list" >&2
        exit 1
        ;;
esac
