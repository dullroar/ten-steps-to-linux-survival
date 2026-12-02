#!/bin/bash
# Run me when: the image builds (called by the Dockerfile as root).
# Runs labs/GROUP/build.sh for each group, in name order, then refreshes the
# man and locate indexes and records tool versions. Network access is allowed.
set -eu
. /book/exercises/linux/env/lib.sh
for d in "$LAB_LABS"/*/; do
    [ -d "$d" ] || continue
    g=$(basename "$d")
    if [ -f "$d/build.sh" ]; then
        echo "build: $g/build.sh"
        install -d -m 0755 "/opt/lab/$g"
        (cd / && LAB_GROUP=$g LAB_BOOK=/book LAB_OUT=/opt/lab/$g bash "$d/build.sh")
    fi
done
lab_finish_build
