#!/bin/bash
# Root exercise environment only (docker.sh root, check, the lab machine). Run me when: a root session of the admin lab starts.
# Replaces the unreachable Ubuntu mirrors by the local file: repository that build.sh made, so
# `sudo apt-get update`, `install` and `dist-upgrade` do their real root-only work with no network.
# Safe to repeat.
set -eu
repo=/opt/lab/admin/repo
[ -s "$repo/Packages" ] || { echo "root-setup: no local repository at $repo" >&2; exit 1; }
install -d -m 0755 -o root -g root /etc/apt/sources.list.d.lab-disabled
for f in /etc/apt/sources.list /etc/apt/sources.list.d/*; do
    [ -f "$f" ] || continue
    case $f in */lab.list) continue ;; esac
    mv "$f" /etc/apt/sources.list.d.lab-disabled/
done
echo "deb [trusted=yes] file:$repo ./" > /etc/apt/sources.list.d/lab.list
# The image build deletes /var/lib/apt/lists/*; restore the usual root-owned state.
install -d -m 0755 -o root -g root /var/lib/apt/lists
install -d -m 0700 -o _apt -g root /var/lib/apt/lists/partial
[ -e /var/lib/apt/lists/lock ] || : > /var/lib/apt/lists/lock
chmod 0640 /var/lib/apt/lists/lock
