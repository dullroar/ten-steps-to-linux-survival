#!/bin/bash
# Run me when: a check needs a terminal. Usage: pty-run.sh "COMMAND LINE"
#
# Runs the command line on a pseudo-terminal, as the reader's shell would, and
# returns its exit status. A quiet background sleep also holds the terminal, so
# "ps -a" (processes with a terminal, not session leaders) lists a row. Without
# one, procps ps exits 1 when nothing matches, and a case that runs under
# "set -e" stops. The sleep ends with the command.
set -u
line=${1:?usage: pty-run.sh "COMMAND LINE"}
exec script --quiet --return --flush --command "sleep 3600 & b=\$!; $line; rc=\$?; kill \$b 2>/dev/null; exit \$rc" /dev/null
