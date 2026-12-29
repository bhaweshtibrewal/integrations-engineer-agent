# Worked example: new sign-ups become CRM contacts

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
