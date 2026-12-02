#!/bin/bash
# Host-side replay of the lab machine rows (C-Step10-055 sudo reboot, C-Step10-056 sudo shutdown -h now).
# Run by docker.sh on the host after the container replay, with the machine already booted.
# Run me when: docker.sh check admin calls it. The work is in replay_host.py (Python 3, standard library).
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
exec python3 -I "$here/replay_host.py"
