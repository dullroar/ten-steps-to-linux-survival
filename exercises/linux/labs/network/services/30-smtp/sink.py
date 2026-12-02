#!/usr/bin/env python3
"""Local SMTP sink. Usage: sink.py ADDRESS PORT SPOOLDIR

Accepts every message and stores it. Nothing is ever delivered or relayed.
For message N the spool holds NNNN.eml (the message as received) and NNNN.env
(the envelope: MAIL FROM and RCPT TO lines). aiosmtpd, Python standard library.
"""
import os
import signal
import sys
import threading

from aiosmtpd.controller import Controller

addr, port, spool = sys.argv[1], int(sys.argv[2]), sys.argv[3]
lock = threading.Lock()


class Sink:
    async def handle_DATA(self, server, session, envelope):
        with lock:
            n = len([f for f in os.listdir(spool) if f.endswith(".eml")]) + 1
            base = os.path.join(spool, "%04d" % n)
            with open(base + ".env", "w") as fh:
                fh.write("mail_from=%s\n" % envelope.mail_from)
                for rcpt in envelope.rcpt_tos:
                    fh.write("rcpt_to=%s\n" % rcpt)
                fh.write("peer=%s\n" % (session.peer,))
            with open(base + ".eml", "wb") as fh:
                fh.write(envelope.original_content)
            os.chmod(base + ".env", 0o644)
            os.chmod(base + ".eml", 0o644)
        return "250 OK message queued in the lab sink"


controller = Controller(Sink(), hostname=addr, port=port, server_hostname="smtp.lab")
controller.start()
done = threading.Event()
signal.signal(signal.SIGTERM, lambda *a: done.set())
signal.signal(signal.SIGINT, lambda *a: done.set())
done.wait()
controller.stop()
