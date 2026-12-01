#!/bin/bash
#
# Run me when: you start, restore or repeat a practice session.
#
# Usage: workspace.sh start|restore|reset|path [PRACTICE_ROOT]
#
#   start    create the practice root and the fixtures (Foo, Invoices)
#   restore  rewrite the fixtures; keep your other files in the root
#   reset    delete the practice root, then create it again
#   path     print the practice root
#
# The root is the argument, else $PRACTICE_ROOT, else "$HOME/practice".
# The script marks each root it creates with the file .practice-root.
# It deletes only a root that has this mark. It never deletes anything else.

set -eu

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
setup=$here/../../samples/setup
cmd=${1:-}
root=${2:-${PRACTICE_ROOT:-$HOME/practice}}
mark=.practice-root

make_fixtures() {
    mkdir --parents -- "$root"
    if [ ! -e "$root/$mark" ]; then
        if [ -n "$(ls -A -- "$root")" ]; then
            echo "workspace: $root exists and is not a practice root; choose another path" >&2
            exit 2
        fi
        echo 'Created by workspace.sh. reset may delete this directory.' > "$root/$mark"
    fi
    bash "$setup" "$root" > /dev/null
    echo "Practice root ready: $root"
}

case $cmd in
    start|restore)
        make_fixtures
        ;;
    reset)
        if [ -d "$root" ]; then
            if [ ! -f "$root/$mark" ]; then
                echo "workspace: $root has no $mark mark; refusing to delete it" >&2
                exit 2
            fi
            rm -rf -- "$root"
        fi
        make_fixtures
        ;;
    path)
        printf '%s\n' "$root"
        ;;
    *)
        echo "usage: workspace.sh start|restore|reset|path [PRACTICE_ROOT]" >&2
        exit 64
        ;;
esac
