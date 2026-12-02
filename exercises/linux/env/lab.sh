#!/bin/bash
# Run me when: you work inside the lab container (installed as the command "lab").
#
# Usage: lab list [GROUP]            groups, or the lessons of a group
#        lab prepare GROUP [LESSON]  seed the fixtures of a lesson in the practice root
#        lab reset                   delete and rebuild the practice root (Foo, Invoices)
#        lab where                   print the practice root
#        lab info                    image, tool versions, services up
#
# "lab prepare" runs labs/GROUP/prepare.sh as you, in the practice root. The
# replay uses the same script, so a reader sees the same fixtures.
set -u
book=/book
labs=$book/${LAB_LABS_DIR:-exercises/linux/labs}
ws="bash $book/exercises/linux/workspace.sh"
cmd=${1:-}
case $cmd in
    list)
        if [ -n "${2:-}" ]; then
            [ -x "$labs/$2/prepare.sh" ] || [ -f "$labs/$2/prepare.sh" ] || { echo "lab: group $2 has no prepare.sh" >&2; exit 1; }
            bash "$labs/$2/prepare.sh" --list
        else
            for d in "$labs"/*/; do [ -d "$d" ] && basename "$d"; done
        fi
        ;;
    prepare)
        g=${2:?usage: lab prepare GROUP [LESSON]}
        [ -f "$labs/$g/prepare.sh" ] || { echo "lab: group $g has no prepare.sh" >&2; exit 1; }
        shift 2
        export LAB_GROUP=$g LAB_BOOK=$book LAB_PRACTICE=$($ws path)
        $ws start >/dev/null
        cd "$LAB_PRACTICE" && bash "$labs/$g/prepare.sh" "$@"
        ;;
    reset) cd / && $ws reset ;;   # never stand in the directory that is deleted
    where) $ws path ;;
    info)
        cat /etc/lab-versions.txt
        echo "services: $(cat /run/lab/started 2>/dev/null | tr '\n' ' ')"
        ;;
    *)
        echo "usage: lab list [GROUP] | prepare GROUP [LESSON] | reset | where | info" >&2
        exit 64
        ;;
esac
