#!/bin/bash
# Replay entry point of the editor lab: replay.sh REPORT. Runs as root in the container
# (see exercises/linux/env/CONTRACT.md). The scenario table is in scenarios.py, the runner in
# runner.py and the terminal driver in vt.py; README.md explains them.
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec python3 -B "$here/runner.py" "$1"
