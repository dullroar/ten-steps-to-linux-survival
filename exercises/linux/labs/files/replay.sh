#!/bin/bash
# Replay entry point: replay.sh REPORT. Runs as root in the root exercise environment.
# Run me when: docker.sh check files calls it. All the work is in run.py and scenarios/.
. /book/exercises/linux/env/lib.sh
report=${1:?usage: replay.sh REPORT}
lab_report_init "$report"
exec python3 -I "$LAB_LABS/files/run.py" "$report" "${@:2}"
