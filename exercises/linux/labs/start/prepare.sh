#!/bin/bash
# Lesson entry point of the start lab: prepare.sh --list | prepare.sh [LESSON]
# Runs as the learner in ~/practice (lab prepare start [LESSON]). Safe to repeat.
# Every lesson says what it leaves behind; none relies on another lesson.
#
# The SSH examples of Step-1.md use the lessons of the network lab, which work from any
# group: lab prepare network ssh-keys | ssh-first-connection | forget-hosts
set -u
home=${HOME:-/home/learner}
case ${1:-help} in
    --list) printf '%s\n' clean samples documents history ;;
    clean)
        # The files that the Try-it boxes of the start chapters create in ~/practice, ~/Documents and the clone.
        rm -rf a.txt tree.txt flat.txt help.txt hello.sh myscript set.txt header.tex bin Documents lsa "$home/Documents" "$home/ten-steps-to-linux-survival"
        echo "prepared start/clean: the Try-it files of the start chapters are gone" ;;
    samples)
        # The two files that sample commands name before their Try-it box makes them.
        printf '%s\n' '#!/bin/bash' 'echo "FOO=$FOO"' > myscript && chmod u+x myscript
        echo Plain text > header.tex
        echo "prepared start/samples: ~/practice/myscript (prints FOO) and ~/practice/header.tex (Plain text)" ;;
    documents)
        # ~/Documents as the Getting Lazy section shows it.
        # The folder itself is kept (a shell that is inside it stays valid); its contents are rebuilt.
        mkdir -p "$home/Documents" && find "$home/Documents" -mindepth 1 -delete && mkdir "$home/Documents/elsewhere" || exit 1
        ( cd "$home/Documents" && touch "Disabled User Accounts.csv" LOLcatz.jpg MyResume.md )
        echo "prepared start/documents: ~/Documents holds Disabled User Accounts.csv, LOLcatz.jpg, MyResume.md and an empty elsewhere/" ;;
    history)
        # A real interactive Bash that ran two commands and exited, so that ~/.bash_history exists.
        printf '%s\n' 'ls' 'pwd' | HISTFILE="$home/.bash_history" bash -i >/dev/null 2>&1
        [ -f "$home/.bash_history" ] || { echo "prepare: no .bash_history was written" >&2; exit 1; }
        echo "prepared start/history: ~/.bash_history exists (an earlier interactive shell)" ;;
    help|*) echo "usage: prepare.sh --list | LESSON" >&2; [ "${1:-help}" = help ] && exit 0; exit 1 ;;
esac
