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

LESSONS="orientation listing parameters viewing standins sorting copying removing touching navigating"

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

lesson_viewing() {
    # 033-041: installrdp (the file the book cats) and a 30-line log in the practice root.
    # /var/log/dmesg and /var/log/syslog come with the image.
    install -m 0755 "$here/fixtures/installrdp" "$practice/installrdp"
    seq 1 30 | sed 's/^/line /' > "$practice/local.log"
}

lesson_standins() { :; }
lesson_sorting() { :; }   # the Try it makes its own stand-in files

lesson_copying() {
    # 080-083: the illustrative cp and mv fences. The Try it that follows builds its own scratch.
    fresh cp-demo;  echo "dear diary" > "$sandbox/cp-demo/diary.txt"
    fresh cpr-demo; ( cd "$sandbox/cpr-demo" && mkdir thisdir && touch thisdir/one thisdir/two )
    fresh mv-demo;  touch "$sandbox/mv-demo/thismonth.log"
}

lesson_removing() {
    # 102-107: the illustrative rm fences; 108-122: the Try it works in ~/practice/scratch
    fresh rm-one;   touch "$sandbox/rm-one/desktop.ini"
    fresh oops;     ( cd "$sandbox/oops" && mkdir MyDissertation && cd MyDissertation \
                      && touch Bibliography.bak Bibliography.doc Dissertation.bak Dissertation.doc )
    fresh bak;      ( cd "$sandbox/bak" && touch Citations.bak Dissertation.bak Thesis.doc )
    mkdir -p "$practice/scratch"
}

lesson_touching() {
    # 123-136: the illustrative touch and mkdir fences, each in its own directory.
    # 137-154: the Try it starts in ~/practice/scratch/MyDissertation.
    fresh touch-empty
    fresh touch-old; touch -d '-5 minutes' "$sandbox/touch-old/NewEmptyDissertation.doc"
    fresh touch-t;   touch "$sandbox/touch-t/NewEmptyDissertation.doc"
    fresh mkdir-demo; bash "$here/../../../../samples/setup" "$sandbox/mkdir-demo" >/dev/null
    mkdir -p "$practice/scratch/MyDissertation"
}

lesson_navigating() {
    # 155-176: illustrative cd fences. `cd ~myuser` needs the account made at image build.
    fresh dissertations; mkdir "$sandbox/dissertations/Dissertations"
    fresh relative;      mkdir "$sandbox/relative/Foo"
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
