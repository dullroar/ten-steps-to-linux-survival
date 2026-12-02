#!/bin/bash
# Run me when: a lab layer image builds (called by Dockerfile.layer as root).
# Usage: layer-build.sh GROUP
# Applies labs/GROUP/packages.layer.txt, absent.txt, layer.sh (and build.sh when
# LAB_RUN_BUILD=1, for a lab that is not part of the common build).
set -eu
. /book/exercises/linux/env/lib.sh
g=${1:?group}
d=$LAB_LABS/$g
export DEBIAN_FRONTEND=noninteractive
pk() { [ -f "$1" ] && sed 's/#.*//' "$1" | tr -s ' \t\n' ' '; true; }
add=$(pk "$d/packages.layer.txt")
gone=$(pk "$d/absent.txt")
install -d -m 0755 "/opt/lab/$g"
if [ "${LAB_RUN_BUILD:-0}" = 1 ] && [ -f "$d/build.sh" ]; then
    (cd / && LAB_GROUP=$g LAB_OUT=/opt/lab/$g bash "$d/build.sh")
fi
if [ -n "${add// /}" ]; then
    apt-get update
    # shellcheck disable=SC2086
    apt-get install -y --no-install-recommends $add
fi
if [ -n "${gone// /}" ]; then
    # shellcheck disable=SC2086
    apt-get purge -y $gone
    for p in $gone; do
        if dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep -q 'install ok installed'; then
            echo "layer: $p is still installed" >&2; exit 1
        fi
    done
fi
if [ -f "$d/layer.sh" ]; then
    (cd / && LAB_GROUP=$g LAB_OUT=/opt/lab/$g bash "$d/layer.sh")
fi
lab_finish_build
