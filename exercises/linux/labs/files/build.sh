#!/bin/bash
# Image build step (root, common image). Run me when: the image builds.
# Gives the files chapter the system pieces its examples print:
#   - the account myuser and group mygroup (the book's `cd ~myuser`, `/home/myuser`)
#   - /var/log/dmesg and /var/log/syslog (the book's tail examples)
set -eu
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

getent group mygroup >/dev/null || groupadd mygroup
getent passwd myuser >/dev/null || useradd --create-home --home-dir /home/myuser --gid mygroup \
    --shell /bin/bash --comment 'Book example account' myuser
passwd --lock myuser >/dev/null
chmod 0755 /home/myuser

# Log fixtures. Owned by the learner so that a second terminal can append a line
# (echo "..." >> /var/log/syslog) while tail -f follows the file.
install -m 0644 -o learner -g learner "$here/fixtures/dmesg" /var/log/dmesg
install -m 0644 -o learner -g learner "$here/fixtures/syslog" /var/log/syslog
