#!/usr/bin/env python3
"""Send your own webhook route the events that break it, signed the way the real sender signs them.

    WEBHOOK_SECRET=... python3 webhook_probe.py http://127.0.0.1:3000/webhooks/stripe --as stripe

  --as NAME          stripe, paddle, github, slack, shopify, lemonsqueezy or standard (Standard Webhooks)
  --secret-env NAME  variable that holds the TEST signing secret (default WEBHOOK_SECRET). It is never printed
  --body FILE        a real test event as JSON, so your code reaches the part that does the work. Its id is replaced
  --count "COMMAND"  a command of yours that prints one whole number: how many rows, credits or orders exist now.
                     Without it nobody can see whether a repeated event counted twice, and the report says so
  --wait SECONDS     how long your queue needs before the count is right (default 2)
  --test-server      needed for an address that is not on this machine. Only your own test server, never the live one

It uses the network for that one address. It changes data in your test database: use a throwaway one.
It does not see: events in the wrong order and work that is lost after the answer. Nor whether the
sender's settings point to this route. Exit 0: no FAIL. Exit 1: at least one FAIL. Exit 2: nothing could be proven.
"""
import argparse
import base64
import binascii
import hashlib
import hmac
import http.client
import json
import os
import re
import shlex
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
import uuid

# seconds: how long the sender waits for the answer, from its own documentation (references/webhook-senders.md).
# Stripe, Lemon Squeezy and Standard Webhooks name no number there: 5 is our rule of thumb.
SENDERS = {
    "stripe": {"seconds": 5, "rule": True, "stamp": True},
    "paddle": {"seconds": 5, "rule": False, "stamp": True},
    "github": {"seconds": 10, "rule": False, "stamp": False},
    "slack": {"seconds": 3, "rule": False, "stamp": True},
    "shopify": {"seconds": 5, "rule": False, "stamp": False},
    "lemonsqueezy": {"seconds": 5, "rule": True, "stamp": False},
    "standard": {"seconds": 5, "rule": True, "stamp": True},
}
LOCAL = {"127.0.0.1", "localhost", "::1"}


def die(text):
    print("webhook_probe: " + text, file=sys.stderr)
    raise SystemExit(2)


def digest(key, data):
    return hmac.new(key, data, hashlib.sha256)


def sign(sender, secret, body, stamp, event_id):
    """The headers the real sender would send with this body."""
    key = secret.encode()
    if sender == "stripe":
        good = digest(key, f"{stamp}.".encode() + body).hexdigest()
        # The real header also carries a v0 entry and entries for debugging: a parser that trips on them fails live.
        return {"Stripe-Signature": f"t={stamp},v1={good},v0={'0' * 64},destination=we_probe"}
    if sender == "paddle":
        return {"Paddle-Signature": f"ts={stamp};h1=" + digest(key, f"{stamp}:".encode() + body).hexdigest()}
    if sender == "github":
        return {"X-Hub-Signature-256": "sha256=" + digest(key, body).hexdigest(), "X-GitHub-Delivery": event_id,
                "X-GitHub-Event": "push"}
    if sender == "slack":
        return {"X-Slack-Signature": "v0=" + digest(key, f"v0:{stamp}:".encode() + body).hexdigest(),
                "X-Slack-Request-Timestamp": str(stamp)}
    if sender == "shopify":
        return {"X-Shopify-Hmac-Sha256": base64.b64encode(digest(key, body).digest()).decode(),
                "X-Shopify-Webhook-Id": event_id, "X-Shopify-Topic": "orders/paid"}
    if sender == "lemonsqueezy":
        return {"X-Signature": digest(key, body).hexdigest(), "X-Event-Name": "order_created"}
    raw = secret[6:] if secret.startswith("whsec_") else secret
    try:
        key = base64.b64decode(raw, validate=True)
    except (binascii.Error, ValueError):
        die("a Standard Webhooks secret is whsec_ and then base64. This one is not")
    good = base64.b64encode(digest(key, f"{event_id}.{stamp}.".encode() + body).digest()).decode()
    return {"webhook-id": event_id, "webhook-timestamp": str(stamp), "webhook-signature": "v1," + good}


def sample(sender):
    now = int(time.time())
    return {
        "stripe": {"id": "", "object": "event", "type": "checkout.session.completed", "created": now,
                   "data": {"object": {"id": "cs_test_probe", "object": "checkout.session", "amount_total": 4900}}},
        "paddle": {"event_id": "", "event_type": "transaction.completed", "data": {"id": "txn_probe", "status": "completed"}},
        "github": {"ref": "refs/heads/main", "repository": {"full_name": "example/probe"}},
        "slack": {"type": "event_callback", "event_id": "", "event_time": now,
                  "event": {"type": "app_mention", "text": "probe"}},
        "shopify": {"id": 1, "total_price": "49.00"},
        "lemonsqueezy": {"meta": {"event_name": "order_created"}, "data": {"type": "orders", "id": "1"}},
        "standard": {"type": "order.paid", "data": {"id": "order_probe"}},
    }[sender]


def with_id(sender, event, event_id):
    event = json.loads(json.dumps(event))
    if sender == "stripe":
        event["id"] = event_id
    elif sender == "paddle":
        event["event_id"] = event_id
    elif sender == "slack":
        event["event_id"] = event_id
    elif sender == "lemonsqueezy":  # no delivery id is documented: the order itself is what must not count twice
        event.setdefault("data", {})["id"] = event_id
    elif sender == "shopify":
        event["probe"] = event_id
    return event


def tamper(body):
    """The same event with its last digit changed (an amount, an id). It stays valid JSON."""
    spots = list(re.finditer(rb"[0-9]", body))
    if not spots:
        return body + b" "
    at = spots[-1].start()
    return body[:at] + (b"1" if body[at:at + 1] != b"1" else b"2") + body[at + 1:]


def new_id(sender):
    return {"stripe": "evt_probe_", "paddle": "evt_probe_", "slack": "EvPROBE", "standard": "msg_probe_"}.get(sender, "") + uuid.uuid4().hex


def post(url, body, headers, seconds):
    """(status or None, seconds taken, text). Redirects are not followed: most senders do not follow them either."""
    parts = urllib.parse.urlsplit(url)
    kind = http.client.HTTPSConnection if parts.scheme == "https" else http.client.HTTPConnection
    link = kind(parts.hostname, parts.port, timeout=max(seconds * 3, 15))
    path = (parts.path or "/") + ("?" + parts.query if parts.query else "")
    began = time.monotonic()
    try:
        link.request("POST", path, body, {"Content-Type": "application/json", "User-Agent": "webhook-probe", **headers})
        answer = link.getresponse()
        text = answer.read(2000).decode("utf-8", "replace")
        return answer.status, time.monotonic() - began, text
    except (OSError, http.client.HTTPException) as err:
        return None, time.monotonic() - began, type(err).__name__
    finally:
        link.close()


def counted(command, wait):
    if not command:
        return None
    time.sleep(wait)
    try:
        done = subprocess.run(shlex.split(command), capture_output=True, text=True, timeout=60)
    except (OSError, ValueError, subprocess.TimeoutExpired) as err:
        die(f"the --count command did not run: {type(err).__name__}")
    found = done.stdout.strip().replace(",", "")
    if done.returncode or not re.fullmatch(r"\d+", found):
        die("the --count command must print one whole number and nothing else")
    return int(found)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--as", dest="sender", required=True, choices=sorted(SENDERS))
    ap.add_argument("--secret-env", default="WEBHOOK_SECRET")
    ap.add_argument("--body")
    ap.add_argument("--count")
    ap.add_argument("--wait", type=float, default=2)
    ap.add_argument("--test-server", action="store_true")
    args = ap.parse_args(argv)
    parts = urllib.parse.urlsplit(args.url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        die("the address must start with http:// or https://")
    if parts.hostname not in LOCAL and not args.test_server:
        die("this address is not on this machine. Add --test-server only for your own test server")
    secret = os.environ.get(args.secret_env, "")
    if not secret.strip():
        die(f"the variable {args.secret_env} is empty. Put the TEST signing secret there")
    if secret != secret.strip():
        die(f"the variable {args.secret_env} has a space or a line break at an end. That alone breaks every signature")
    event = sample(args.sender)
    if args.body:
        try:
            with open(args.body, encoding="utf-8-sig") as handle:
                event = json.load(handle)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as err:
            die(f"{args.body} is not readable JSON: {type(err).__name__}")
        if not isinstance(event, dict) or not event:
            die(f"{args.body} holds no event: one JSON object is needed")
    who, limit = SENDERS[args.sender], SENDERS[args.sender]["seconds"]
    rows = []

    def add(mark, what, fix=""):
        rows.append(mark)
        print(f"  {mark:<10} {what}" + (f"\n             {fix}" if fix and mark != "ok" else ""))

    def send(age=0, change=None, headers=None, event_id=None, key=None, odd=False):
        event_id = event_id or new_id(args.sender)
        data = with_id(args.sender, event, event_id)
        if odd:  # the same event written with other spacing and a letter outside ASCII
            data["probe_note"] = "Zoë"
            body = json.dumps(data, indent=3, ensure_ascii=False).encode()
        else:
            body = json.dumps(data, separators=(",", ":")).encode()
        made = sign(args.sender, key or secret, body, int(time.time()) - age, event_id)
        if change:
            body = change(body)
        return post(args.url, body, made if headers is None else headers, limit)

    print(f"{args.sender} events to {parts.scheme}://{parts.netloc}{parts.path}")
    start = counted(args.count, 0)
    first = new_id(args.sender)
    status, took, text = send(event_id=first)
    if status is None:
        die(f"no answer from the address ({text}). Is the server running?")
    if not 200 <= status < 300:
        print(f"  STOP       a correctly signed event got {status}. So a refusal below would prove nothing")
        print("             Check in this order: is it this route, is it this endpoint's test secret, is the signature made over")
        print("             the raw body before any JSON parser (references/webhook-senders.md), is the clock right")
        return 2
    add("ok", f"a correctly signed event is accepted ({status}, {took:.1f} s)")
    if took > limit:
        add("FAIL", f"the answer took {took:.1f} s, the limit is {limit} s" + (" (our rule of thumb)" if who["rule"] else ""),
            "Store the event, answer 200, do the work after. A late answer is sent again")
    after = counted(args.count, args.wait)
    works = after is not None and after == start + 1
    if after is not None and not works:
        add("NOT PROVEN", f"your count went from {start} to {after} for one event and should go up by 1",
            "Give --body a real test event your code acts on. Or use a longer --wait. The rows about double work stay open")

    raw = send(odd=True)[0]
    if raw is None or not 200 <= raw < 300:
        add("FAIL", f"the same event with other spacing and an accent is refused ({raw})",
            "The signature is checked on parsed and rewritten JSON. Use the raw bytes, or real events fail now and then")
    else:
        add("ok", "the signature is checked on the raw bytes (other spacing and an accent pass)")

    before = counted(args.count, args.wait)
    bad = [
        ("one changed digit", dict(change=tamper), "Compare the signature before you do anything else"),
        ("no signature at all", dict(headers={}), "A missing header must be refused, not skipped"),
        ("a signature made with another secret", dict(key="whsec_" + base64.b64encode(b"another-secret-of-32-characters!").decode()),
         "The secret is not used in the check"),
    ]
    if who["stamp"]:
        bad.append(("signed 10 minutes ago", dict(age=600), "Refuse a time stamp that is more than 5 minutes away from now"))
    for name, how, fix in bad:
        got = send(**how)[0]
        if got is not None and 400 <= got < 500:
            add("ok", f"{name}: refused ({got})")
        elif got is not None and 200 <= got < 300:
            add("FAIL", f"{name}: accepted ({got})", fix)
        else:
            add("FAIL", f"{name}: the route broke ({got}) and did not refuse", "Answer 400 or 401. After a 500 the sender tries again and again")
    if not who["stamp"]:
        add("NOT PROVEN", f"{args.sender} signs no time stamp, so an old event cannot be told from a new one",
            "The id of the delivery is your only protection. Keep the ids, do not delete them after a few minutes")
    now = counted(args.count, args.wait)
    if before is not None and now != before:
        add("FAIL", f"refused events still changed your data: the count went from {before} to {now}", "Do the check before the work")

    again = send(event_id=first)[0]
    if again is None or not 200 <= again < 300:
        add("FAIL", f"the same event a second time got {again}", "Answer 200 to an event you know. Anything else makes the sender repeat it")
    rush, answers = new_id(args.sender), []
    group = [threading.Thread(target=lambda: answers.append(send(event_id=rush)[0])) for _ in range(5)]
    for one in group:
        one.start()
    for one in group:
        one.join()
    end = counted(args.count, args.wait)
    if any(x is None or x >= 500 for x in answers):
        add("FAIL", "five copies at the same moment: the route broke on " + str(sum(x is None or x >= 500 for x in answers)),
            "Let the database refuse the second row and treat that as 'already done'")
    if works:
        grown = end - now
        if grown == 1:
            add("ok", "the same event later, then a new one five times at once: counted once")
        else:
            add("FAIL", f"one new event in five copies and one repeat: your count grew by {grown}, it must be 1",
                "A look first and an insert after lets two copies through. Put a UNIQUE rule on the event id and insert that first")
    else:
        add("NOT PROVEN", "whether a repeated event counts twice: the answer is 200 either way",
            "Run it again with --count, for example --count \"sqlite3 test.db 'select count(*) from payments'\"")
    if args.sender == "slack":
        got, _, text = post(args.url, *(lambda b: (b, sign("slack", secret, b, int(time.time()), "")))(b'{"type":"url_verification","challenge":"probe-3f9"}'), 3)
        add("ok" if got == 200 and "probe-3f9" in text else "FAIL", "the address check from Slack gets its challenge back", "Send the value of challenge back as the answer")
    fails, open_ = rows.count("FAIL"), rows.count("NOT PROVEN")
    print(f"{fails} FAIL, {open_} NOT PROVEN, {rows.count('ok')} ok. Not tested: wrong order, work lost after the answer, the sender's own settings.")
    return 1 if fails else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (socket.gaierror, KeyboardInterrupt):
        sys.exit(2)
