#!/usr/bin/env python3
"""Local WHOIS server. Usage: whois.py ADDRESS PORT RECORDFILE QUERYLOG

Reads one query line from each client, appends it to QUERYLOG and answers with
the contents of RECORDFILE. The record is a fixture shaped like the book's.
"""
import socketserver
import sys

addr, port, record, qlog = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
data = open(record, "rb").read().replace(b"\n", b"\r\n")


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        query = self.rfile.readline(512).decode("utf-8", "replace").strip()
        with open(qlog, "a") as fh:
            fh.write(query + "\n")
        self.wfile.write(data)


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


Server((addr, port), Handler).serve_forever()
