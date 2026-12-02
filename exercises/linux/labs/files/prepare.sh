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

LESSONS="orientation listing parameters viewing standins sorting copying removing touching navigating permissions archives links disk softpaths diff"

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

lesson_permissions() {
    # 202-219: the `#` prompt blocks run in ~/sandbox/root-demo (run this lesson in the root
    # environment: docker.sh root). It holds foo, 17 bytes, mode 744, owned by whoever runs this.
    # 220-240: the Try it, from ~/practice/Lab/Baz, with the scratch directory of the earlier trail.
    fresh root-demo
    echo "echo Hello world" > "$sandbox/root-demo/foo"
    chmod 744 "$sandbox/root-demo/foo"
    mkdir -p "$practice/scratch" "$practice/Lab/Bar" "$practice/Lab/Baz"
}

lesson_archives() {
    # 241-248: zip in an empty Foo; 250-258: tar on a Foo that holds a b c d/e;
    # 259-276: the Try it, from ~/practice/scratch, on the practice Foo that
    # earlier exercises left with Bar and Xyzzy/Something in it.
    fresh zip-demo; mkdir "$sandbox/zip-demo/Foo"
    fresh tar-demo; bash "$here/../../../../samples/setup" "$sandbox/tar-demo" >/dev/null
    fresh untgz;    tar czf "$sandbox/untgz/Foo.tgz" -C "$sandbox/tar-demo" Foo
    mkdir -p "$practice/scratch" "$practice/Foo/Bar" "$practice/Foo/Xyzzy/Something"
}

lesson_links() {
    # 277-292: soft and hard links in ~/sandbox/links-demo (a b c, d/e).
    # 303-317: broken links in ~/sandbox/links-broken: b, B and d/b are one file, Dee -> d, MyThesis.doc -> a.
    # 293-302 and 318-333: the Try it works in the practice Foo.
    fresh links-demo
    ( cd "$sandbox/links-demo" && touch a b c && mkdir d && touch d/e )
    fresh links-broken
    ( cd "$sandbox/links-broken" && touch a b c && mkdir d && touch d/e && ln b B && ln b d/b \
      && ln -s d Dee && ln -s a MyThesis.doc )
}

lesson_disk() {
    # 335: `du` in /tmp. The book's /tmp holds a few directories; make some, one with a space in its name.
    rm -rf /tmp/dutest
    mkdir -p "/tmp/dutest/VS Crashes" /tmp/dutest/.hidden /tmp/dutest/plain
    head -c 6000 /dev/zero > "/tmp/dutest/plain/data"
}

lesson_softpaths() {
    # 346-357: `rm -rf *` and the soft link sample, in ~/sandbox/softlinks/Foo (a b c, d/e).
    # 359-370: the Try it does the same in the practice Foo.
    fresh softlinks
    bash "$here/../../../../samples/setup" "$sandbox/softlinks" >/dev/null
}

lesson_diff() {
    # 371-374: ~/sandbox/diff holds Step02.bak and Step02.md (this chapter, and the same
    # chapter without its "Most people think of diff" paragraph, which stands in for the
    # author's backup), plus orig.conf and new.conf as printed in the book.
    # 375-386: the Try it works in ~/practice/scratch.
    fresh diff
    local ch=/book/Step02.md
    local first
    first=$(grep -n '^Most people think of \[`diff`\]' "$ch" | head -n 1 | cut -d: -f1)
    cp "$ch" "$sandbox/diff/Step02.md"
    sed "${first},$((first + 3))d" "$ch" > "$sandbox/diff/Step02.bak"
    printf 'FOO=1\n\nSOME=THINGS\nSTAY=THE\nSAME=ALWAYS\n\nBAR=Xyzzy\n' > "$sandbox/diff/orig.conf"
    printf 'FOO=2\n\nSOME=THINGS\nSTAY=THE\nSAME=ALWAYS\n\n' > "$sandbox/diff/new.conf"
    mkdir -p "$practice/scratch"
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
