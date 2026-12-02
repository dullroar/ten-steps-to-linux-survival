#!/usr/bin/env python3
"""Drive an interactive program through a real pseudo-terminal.

Run me when: docker.sh smoke types into the reader shell.

Usage: pty_drive.py [--timeout SECONDS] -- COMMAND [ARG...] < script

The script has one line for each step: COMMAND TAB REGEX [TAB EXPECTED_STATUS].
The line is typed into the shell. The step passes when the output of the
command matches REGEX (Python re, search, multiline) and the status equals
EXPECTED_STATUS (default 0). Lines that start with # and blank lines are
ignored. After the last line the driver types exit and waits for the program.
Prints one ok or FAIL line for each step. Exit status: 0 all passed, 1 a step
failed, 2 the program did not respond in time. Standard library only.
"""
import os
import pty
import re
import select
import signal
import struct
import sys
import termios
import time
import fcntl

ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07|\x1b[()][A-Z0-9]|\r")


def main(argv):
    timeout = 60.0
    args = argv[1:]
    if args[:1] == ["--timeout"]:
        timeout = float(args[1])
        args = args[2:]
    if args[:1] == ["--"]:
        args = args[1:]
    steps = []
    for line in sys.stdin.read().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        steps.append((parts[0], parts[1] if len(parts) > 1 else "", int(parts[2]) if len(parts) > 2 else 0))

    pid, fd = pty.fork()
    if pid == 0:
        os.execvp(args[0], args)
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 500, 0, 0))
    buf = ""

    def read_until(pattern, limit):
        nonlocal buf
        end = time.time() + limit
        while True:
            m = re.search(pattern, buf)
            if m:
                return m
            left = end - time.time()
            if left <= 0:
                return None
            r, _, _ = select.select([fd], [], [], min(left, 0.5))
            if r:
                try:
                    data = os.read(fd, 65536)
                except OSError:
                    data = b""
                if not data:
                    return None
                buf += ANSI.sub("", data.decode("utf-8", "replace"))

    ok = True
    prompt = r"\$ $"
    # Make a plain, recognisable prompt first.
    if read_until(r"[$#] ?$", timeout) is None:
        print("FAIL no prompt; output so far:\n" + buf)
        os.kill(pid, signal.SIGKILL)
        return 2
    for command, regex, want in steps:
        buf = ""
        os.write(fd, (command + '; echo "@@RC:$?@@"\n').encode())
        m = read_until(r"@@RC:(\d+)@@", timeout)
        if m is None:
            print("FAIL (no response) " + command + "\n" + buf)
            os.kill(pid, signal.SIGKILL)
            return 2
        status = int(m.group(1))
        out = buf[:m.start()]
        # drop the echo of the typed line
        echo = out.find('@@RC:$?@@')
        if echo >= 0:
            nl = out.find("\n", echo)
            out = out[nl + 1:] if nl >= 0 else ""
        good = status == want and (not regex or re.search(regex, out, re.M))
        print(("ok   " if good else "FAIL ") + command + ("" if good else "\n  status %d (want %d); output:\n%s" % (status, want, out)))
        ok = ok and good
        # wait for the next prompt
        read_until(r"[$#] ?$", 5)
    os.write(fd, b"exit\n")
    end = time.time() + 20
    status = None
    while time.time() < end:
        try:
            r, _, _ = select.select([fd], [], [], 0.2)
            if r:
                if not os.read(fd, 65536):
                    pass
        except OSError:
            pass
        p, st = os.waitpid(pid, os.WNOHANG)
        if p:
            status = st
            break
    if status is None:
        os.kill(pid, signal.SIGKILL)
        print("FAIL the program did not exit after exit")
        return 2
    print("exit status of the program: %d" % os.waitstatus_to_exitcode(status))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
