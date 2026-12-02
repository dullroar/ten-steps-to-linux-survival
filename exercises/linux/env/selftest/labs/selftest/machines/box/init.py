#!/usr/bin/python3
"""Tiny init for the dispatcher self-test. PID 1 of the machine.

SIGUSR1 reboots, SIGUSR2 powers off, SIGTERM exits. Boot count lives on the
persistent layer (/var/lib/selftest); /run is a tmpfs and starts empty.
"""
import ctypes, os, signal, sys

RB_AUTOBOOT, RB_POWER_OFF = 0x01234567, 0x4321FEDC
libc = ctypes.CDLL(None, use_errno=True)

os.makedirs("/var/lib/selftest", exist_ok=True)
path = "/var/lib/selftest/boots"
boots = int(open(path).read()) + 1 if os.path.exists(path) else 1
open(path, "w").write(str(boots))
open("/var/lib/selftest/persist", "a").write("boot %d\n" % boots)
open("/run/booted", "w").write(str(boots))

def do(cmd):
    def handler(signum, frame):
        os.sync()
        libc.reboot(cmd)
        os._exit(99)  # not reached when the machine really stops
    return handler

signal.signal(signal.SIGUSR1, do(RB_AUTOBOOT))
signal.signal(signal.SIGUSR2, do(RB_POWER_OFF))
signal.signal(signal.SIGTERM, lambda s, f: os._exit(0))
while True:
    try:
        os.waitpid(-1, os.WNOHANG)
    except ChildProcessError:
        pass
    signal.pause()
