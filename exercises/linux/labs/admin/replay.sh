#!/bin/bash
# Replay entry point: replay.sh REPORT. Runs as root in the root exercise environment.
# Run me when: docker.sh check admin calls it. All the work is in run.py and scenarios/.
# The two rows that need a machine with its own init (sudo reboot, sudo shutdown -h now)
# are replayed on the host by machines/box/replay-host.sh.
. /book/exercises/linux/env/lib.sh
report=${1:?usage: replay.sh REPORT}
lab_report_init "$report"
exec python3 -I "$LAB_LABS/admin/run.py" "$report" "${@:2}"
