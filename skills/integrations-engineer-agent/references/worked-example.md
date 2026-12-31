# Worked example: a paid order that counted five times

Invented shop, "Kiln & Clay": one founder, a small web app, Stripe's signature format. The run is real: start
`scripts/sample_receiver.py --mistakes` and probe it, then start it again without `--mistakes`.

**She says:** "Payments work. Last week one customer got three confirmation mails."

**First run, against the test database:**

```text
$ python3 scripts/webhook_probe.py http://127.0.0.1:8798/webhooks/stripe --as stripe \
    --count "sqlite3 shop.db 'select count(*) from orders'"
stripe events to http://127.0.0.1:8798/webhooks/stripe
  ok         a correctly signed event is accepted (200, 0.2 s)
  FAIL       the same event with other spacing and an accent is refused (400)
             The signature is checked on parsed and rewritten JSON. Use the raw bytes, or real events fail now and then
  ok         one changed digit: refused (400)
  FAIL       no signature at all: accepted (200)
             A missing header must be refused, not skipped
  ok         a signature made with another secret: refused (400)
  FAIL       signed 10 minutes ago: accepted (200)
             Refuse a time stamp that is more than 5 minutes away from now
  FAIL       refused events still changed your data: the count went from 1 to 3
             Do the check before the work
  FAIL       one new event in five copies and one repeat: your count grew by 5, it must be 1
             A look first and an insert after lets two copies through. Put a UNIQUE rule on the event id and insert that first
5 FAIL, 0 NOT PROVEN, 3 ok. Not tested: wrong order, work lost after the answer, the sender's own settings.
```

**What the agent says.** "Two of these cost money. Anyone who knows the address can create a paid order, because a request
without a signature is let through. And two copies at the same moment both count, which is what your customer saw: your code
looks for the id first and stores it after the mail went out. The other lines are the reason some real events fail."

**Four edits:** raw bytes before the parser, a missing header is refused, a time stamp older than 5 minutes is refused, the event
id goes into a table with a primary key in the same transaction as the order.

**Second run:**

```text
stripe events to http://127.0.0.1:8798/webhooks/stripe
  ok         a correctly signed event is accepted (200, 0.0 s)
  ok         the signature is checked on the raw bytes (other spacing and an accent pass)
  ok         one changed digit: refused (400)
  ok         no signature at all: refused (400)
  ok         a signature made with another secret: refused (400)
  ok         signed 10 minutes ago: refused (400)
  ok         the same event later, then a new one five times at once: counted once
0 FAIL, 0 NOT PROVEN, 7 ok. Not tested: wrong order, work lost after the answer, the sender's own settings.
```

**Still open, said plainly:** wrong order of events, mails that fail after the answer and whether the live endpoint has the live
secret. She sends one test event from the sender's dashboard to the live address and reads its answer there.

# The other direction: new sign-ups become CRM contacts

Invented company, vendor and numbers.

## Task

"When someone signs up for Acme Boards, create a contact in our CRM (Vendor V). When the CRM marks a contact as a
customer, mark the account as paid-interest in our app." Done when both directions work in test mode with proof.

## Decisions

1. Outbound: a queue job runs on each sign-up and calls `POST /contacts` on Vendor V with an idempotency key of
   `signup-<account id>`.
2. Inbound: a webhook route `/hooks/vendor-v` checks the signature, refuses events older than 5 minutes, dedupes by
   event id and queues the work.
3. One adapter module `vendor_v.py`. Nothing else imports the vendor SDK.

## Tests written

| Test | Result |
|---|---|
| 503 twice then 201: one contact, three calls, same idempotency key | pass |
| 429 with `Retry-After: 2` waits 2 seconds | pass |
| Webhook with one changed byte: 401 | pass |
| Same event id twice: state changes once | pass |
| Event signed 10 minutes ago: refused | pass |
| Log capture after a failed call shows no token | pass |

## Proof run (test mode, secrets removed)

```text
step 1 sign up test user t-0041                         ok
step 2 job sends POST /contacts (key signup-t-0041)     201 in 340 ms
step 3 CRM shows contact t-0041                         ok
step 4 CRM marks t-0041 as customer, sends webhook      ok
step 5 webhook verified, queued, processed              200 in 45 ms
step 6 app shows account t-0041 as paid-interest        ok
step 7 same webhook replayed                            200, no change
Steps passed: 7 of 7. Label for guides: proven.
```

## Hand-back

Branch with code and 6 tests, the proof transcript above, one review flag: signature check goes to Security Engineer
Agent before merge.
