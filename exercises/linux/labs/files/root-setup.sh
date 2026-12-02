#!/bin/bash
# Root exercise environment only. Run me when: docker.sh root or check starts the files lab.
# The book's root-prompt examples (chown, chgrp) name the user and group `git`.
set -eu
getent group git >/dev/null || groupadd --system git
getent passwd git >/dev/null || useradd --system --gid git --no-create-home --shell /usr/sbin/nologin git
