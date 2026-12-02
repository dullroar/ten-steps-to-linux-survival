#!/bin/bash
# Image build step (root, common image). Run me when: the image builds.
# Gives the operations chapter the system pieces its examples print:
#   - /var/log/dmesg holds the book's line
#       [   15.828463] EXT4-fs (dm-1): re-mounted. Opts: errors=remount-ro
#     (Step08: cat /var/log/dmesg | grep -i error). The files lab seeds the file
#     (build.sh of labs/files runs first, in name order); this step only adds that one line,
#     after the third line, so the last 15 lines that `tail dmesg` and `tail -n 15 dmesg`
#     print in Step02 stay as the files lab asserts them.
# The man and info pages and their indexes come from packages.txt and the image build
# (mandb runs after every lab hook).
set -eu

f=/var/log/dmesg
[ -f "$f" ] || { echo "operations/build.sh: $f missing (labs/files/build.sh must run first)" >&2; exit 1; }
line='[   15.828463] EXT4-fs (dm-1): re-mounted. Opts: errors=remount-ro'
if ! grep -qxF "$line" "$f"; then
    sed -i "3a\\
$line" "$f"
fi
# Exactly one line with "error" in any case, as the book's pipeline prints.
[ "$(grep -ci error "$f")" = 1 ] || { echo "operations/build.sh: $f must hold exactly one error line" >&2; exit 1; }
chown learner:learner "$f"
chmod 0644 "$f"
