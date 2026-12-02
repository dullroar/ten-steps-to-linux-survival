#!/bin/bash
# Replay entry point of the operations lab: replay.sh REPORT. Runs as root in the root
# exercise environment (see exercises/linux/env/CONTRACT.md). The scenario table is in
# scenarios.py and the runner in runner.py; README.md explains both.
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec python3 -B "$here/runner.py" "$1"
