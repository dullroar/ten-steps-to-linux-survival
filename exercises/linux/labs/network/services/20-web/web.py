#!/usr/bin/env python3
"""Small HTTP/1.1 web server for the lab. Usage: web.py ADDRESS PORT DOCROOT ACCESSLOG

Serves static files and writes one line per request to ACCESSLOG:
CLIENT METHOD PATH STATUS USER-AGENT. Python standard library only.
"""
import functools
import http.server
import sys

addr, port, docroot, logfile = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]


class Handler(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "labweb/1.0"

    def send_header(self, keyword, value):
        # the book shows the header as Content-Type; python's own spelling is Content-type
        super().send_header("Content-Type" if keyword.lower() == "content-type" else keyword, value)

    def log_request(self, code="-", size="-"):
        with open(logfile, "a") as fh:
            fh.write("%s %s %s %s %s\n" % (self.client_address[0], self.command, self.path, code, self.headers.get("User-Agent", "-")))

    def log_message(self, fmt, *args):
        pass


class Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


Server((addr, port), functools.partial(Handler, directory=docroot)).serve_forever()
