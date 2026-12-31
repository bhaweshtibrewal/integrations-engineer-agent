#!/usr/bin/env python3
"""An invented shop's webhook route on this machine, to try webhook_probe.py on.

    WEBHOOK_SECRET=test_secret python3 sample_receiver.py --mistakes     (or without --mistakes: the repaired one)

It takes Stripe's signature format on http://127.0.0.1:8798/webhooks/stripe and keeps paid orders in a file named by
--db (default: a new temporary file, printed at the start). The repaired half is short enough to copy the idea from.
"""
import argparse
import hashlib
import hmac
import http.server
import json
import os
import sqlite3
import sys
import tempfile
import time


def good_signature(header, body, secret):
    stamp, given = "", []
    for part in header.split(","):
        name, _, value = part.strip().partition("=")
        if name == "t":
            stamp = value
        elif name == "v1":
            given.append(value)
    if not stamp.isdigit() or abs(time.time() - int(stamp)) > 300:
        return False
    want = hmac.new(secret.encode(), stamp.encode() + b"." + body, hashlib.sha256).hexdigest()
    return any(hmac.compare_digest(want.encode(), g.encode()) for g in given)


def repaired(db, header, body, secret):
    if not good_signature(header, body, secret):
        return 400
    event = json.loads(body)
    with sqlite3.connect(db, timeout=10) as link:  # one transaction: the id and the work, or neither
        new = link.execute("insert or ignore into seen values (?)", (event["id"],)).rowcount
        if new and event["type"] == "checkout.session.completed":
            link.execute("insert into orders (cents) values (?)", (event["data"]["object"]["amount_total"],))
    return 200


def mistakes(db, header, body, secret):
    event = json.loads(body)  # parsed before the check
    if header:  # no header: the check is skipped
        parts = dict(p.split("=", 1) for p in header.split(","))
        again = json.dumps(event, separators=(",", ":")).encode()  # not the raw bytes, and no look at the time
        want = hmac.new(secret.encode(), parts["t"].encode() + b"." + again, hashlib.sha256).hexdigest()
        if want != parts["v1"]:
            return 400
    with sqlite3.connect(db, timeout=10) as link:
        if link.execute("select 1 from seen where id=?", (event["id"],)).fetchone():
            return 200
    time.sleep(0.2)  # the mail goes out here, and a second copy walks past the look above
    with sqlite3.connect(db, timeout=10) as link:
        link.execute("insert or ignore into seen values (?)", (event["id"],))
        link.execute("insert into orders (cents) values (?)", (event["data"]["object"]["amount_total"],))
    return 200


def server(db, secret, wrong, port=8798):
    with sqlite3.connect(db) as link:
        link.execute("create table if not exists seen (id text primary key)")
        link.execute("create table if not exists orders (cents integer)")

    class Route(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            try:
                status = (mistakes if wrong else repaired)(db, self.headers.get("Stripe-Signature") or "", body, secret)
            except Exception:
                status = 500
            self.send_response(status)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *_):
            pass

    return http.server.ThreadingHTTPServer(("127.0.0.1", port), Route)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mistakes", action="store_true")
    ap.add_argument("--db")
    ap.add_argument("--port", type=int, default=8798)
    a = ap.parse_args()
    if not os.environ.get("WEBHOOK_SECRET"):
        sys.exit("sample_receiver: set WEBHOOK_SECRET to any test value")
    path = a.db or os.path.join(tempfile.mkdtemp(prefix="sample-receiver-"), "shop.db")
    run = server(path, os.environ["WEBHOOK_SECRET"], a.mistakes, a.port)
    print(f"http://127.0.0.1:{run.server_port}/webhooks/stripe  database: {path}", flush=True)
    try:
        run.serve_forever()
    except KeyboardInterrupt:
        pass
