#!/bin/bash
# Lesson entry point of the admin lab. Run me when: you want the fixtures of one lesson.
#
#   prepare.sh --list      the lessons, one per line
#   prepare.sh [LESSON]    seed the lesson, as you, in the practice root (default: etc)
#
# The reader runs it as `lab prepare admin LESSON` (after `lab reset` for a fresh start).
# The replay runs the same script. Safe to repeat: every directory a lesson owns is rebuilt.
# Each lesson works in its own directory ~/practice/admin/LESSON (a "fresh scratch
# directory"); a lesson says where its blocks run. No lesson relies on another one.
# Lessons marked (root) are for the root exercise environment (docker.sh root --as learner admin).
set -eu
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
practice=${LAB_PRACTICE:-$HOME/practice}
lab=/opt/lab/admin

LESSONS="etc services packages which locate foo-book foo-try cron signals status markdown chain installrdp machine"

scratch() { # LESSON  an empty ~/practice/admin/LESSON
    rm -rf -- "$practice/admin/$1"
    mkdir -p -- "$practice/admin/$1"
}

lesson_etc() { scratch etc; }          # the Try it on /etc and `man 5 hosts`

lesson_services() {                    # (root) /etc/init.d/samba: the daemons must be running first
    if sudo -n true 2>/dev/null; then
        sudo -n /etc/init.d/samba start >/dev/null
        for _ in $(seq 40); do ss -ltn 2>/dev/null | grep -q '127.0.0.1:445' && break; sleep 0.25; done
        echo "samba is running (nmbd and smbd); the book's blocks run as root: docker.sh root admin"
    else
        echo "this lesson needs the root exercise environment: docker.sh root admin, then /etc/init.d/samba start"
    fi
}

lesson_packages() {                    # (root) apt-get and dpkg, from the local repository
    scratch packages
    install -m 0644 "$lab/somesoftware.deb" "$practice/admin/packages/somesoftware.deb"
}

lesson_which() { scratch which; }      # which, in a scratch directory

lesson_locate() { scratch locate; }    # (root for the last blocks) md5 files, locate, updatedb

lesson_foo-book() {                    # ~/foo, executable, as the book's `ls -l foo` shows it
    printf '#!/bin/bash\necho foo ran\n' > "$HOME/foo"
    chmod 770 "$HOME/foo"
}

lesson_foo-try() { scratch foo-try; }  # the Try it: you write foo yourself

lesson_cron() {                        # (root for the last block) crontab; a vi-free EDITOR for scripts
    scratch cron
}

lesson_signals() { scratch signals; }  # kill -s 9 $!

lesson_status() {                      # ls foo / ls bar: foo exists (empty), bar does not
    scratch status
    : > "$practice/admin/status/foo"
}

lesson_markdown() {                    # the grep chain of the appendix, on two small Markdown files
    scratch markdown
    printf 'See [Important System\nDirectories.](http://example.invalid/systemdirs.html)\n' > "$practice/admin/markdown/one.md"
    printf 'if [ $rc = 0 ]; then\n  echo fine\nfi\nA line with [both] brackets.\nif [ $rc != 0 -a -n "$pdfinfo"\n' > "$practice/admin/markdown/two.md"
}

lesson_chain() { scratch chain; }      # && chains in a scratch directory

lesson_installrdp() {                  # (root) the install script, the container version
    scratch installrdp
    sudo -n apt-get update >/dev/null 2>&1 || echo "run sudo apt-get update first (root exercise environment)"
    install -m 0755 "$here/fixtures/installrdp" "$practice/admin/installrdp/installrdp"
}

lesson_machine() {                     # host side: docker.sh machine up admin / shell admin / down admin
    echo "this lesson runs on the host: docker.sh machine up admin; docker.sh machine shell admin"
}

case ${1:-etc} in
    --list) for l in $LESSONS; do echo "$l"; done ;;
    *)
        for l in $LESSONS; do
            if [ "$l" = "${1:-etc}" ]; then "lesson_$l"; echo "prepared admin/$l"; exit 0; fi
        done
        echo "prepare.sh: unknown lesson ${1}; try --list" >&2
        exit 1
        ;;
esac
