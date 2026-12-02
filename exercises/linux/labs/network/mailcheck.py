#!/usr/bin/env python3
"""Check the message captured by the lab SMTP sink. Run me when: replay.py asserts the email row.

Usage: mailcheck.py SPOOLDIR --subject S --from-header H --rcpt R --attachment FILE [--count N]
Exits 0 when the spool holds exactly N messages (default 1) and the last one matches: the
Subject header, the From header, the envelope recipient and an attachment that has the
file name and the exact bytes of FILE.
"""
import argparse
import email
import email.policy
import glob
import os
import sys

ap = argparse.ArgumentParser()
ap.add_argument("spool")
ap.add_argument("--subject", required=True)
ap.add_argument("--from-header", required=True)
ap.add_argument("--rcpt", required=True)
ap.add_argument("--attachment", required=True)
ap.add_argument("--count", type=int, default=1)
a = ap.parse_args()

files = sorted(glob.glob(os.path.join(a.spool, "*.eml")))
if len(files) != a.count:
    sys.exit("spool holds %d messages, wanted %d" % (len(files), a.count))
raw = open(files[-1], "rb").read()
msg = email.message_from_bytes(raw, policy=email.policy.default)
env = open(files[-1][:-4] + ".env").read().split("\n")
problems = []
if msg["Subject"] != a.subject:
    problems.append("Subject is %r" % msg["Subject"])
if a.from_header not in str(msg["From"]):
    problems.append("From is %r" % msg["From"])
if "rcpt_to=" + a.rcpt not in env:
    problems.append("envelope recipients %r" % [e for e in env if e.startswith("rcpt_to=")])
want = open(a.attachment, "rb").read()
name = os.path.basename(a.attachment)
found = [p for p in msg.walk() if p.get_filename() == name]
if not found:
    problems.append("no attachment named %s" % name)
elif found[0].get_payload(decode=True) != want:
    problems.append("attachment bytes differ")
if problems:
    sys.exit("; ".join(problems))
print("message ok: Subject, From, recipient and the bytes of %s" % name)
