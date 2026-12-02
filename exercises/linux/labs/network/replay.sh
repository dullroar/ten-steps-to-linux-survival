#!/bin/bash
# Replay entry point: replay.sh REPORT. Runs as root in the root exercise environment.
# The work is done by replay.py from the table scenarios.txt. See README.md.
. /book/exercises/linux/env/lib.sh
lab_report_init "$1"
exec python3 -I "$LAB_LABS/network/replay.py" "$1"
