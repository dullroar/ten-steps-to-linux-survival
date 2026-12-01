#!/bin/bash
# Run me when: you want a disposable Linux userspace for the practice root.
#
# Usage: docker.sh shell      open Bash in a new container with the fixtures ready
#        docker.sh test       run test_workspace.sh in a new container
#
# The container is removed when it exits. This is the reset command: run
# "docker.sh shell" again for a fresh practice root. Your files are not
# mounted, except the book exercises and samples, which are read-only.

set -eu
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo=$(cd -- "$here/../../.." && pwd)
image=${PRACTICE_IMAGE:-ubuntu:24.04}

run() {
    docker run --rm --user 1000:1000 -e HOME=/tmp/home \
        -v "$repo/exercises:/book/exercises:ro" \
        -v "$repo/samples:/book/samples:ro" \
        "$@"
}

case ${1:-} in
    shell)
        run -it -w /tmp/home "$image" bash -c \
            'mkdir -p "$HOME" && bash /book/exercises/linux/workspace.sh start && cd "$HOME/practice" && exec bash'
        ;;
    test)
        run "$image" bash -c 'mkdir -p "$HOME" && bash /book/exercises/linux/test_workspace.sh'
        ;;
    *)
        echo "usage: docker.sh shell|test" >&2
        exit 64
        ;;
esac
