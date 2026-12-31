# Third-party APIs and webhooks

Calls your product makes to another service, and the traps around sign-in and checkout. The numbers are rules of thumb. Each rule
has a test the builder writes.

## Outbound API clients

| Rule | How | Test the builder writes |
|---|---|---|
| Auth | Read the key or token from the secret store at call time. Never log it. Refresh OAuth tokens before they expire. | A log capture shows no token after a failed call. |
| Timeouts | Set a connect and a read timeout on every call (for example 5 and 20 seconds). | A fake server that never answers makes the call fail within the timeout. |
| Retries | Retry only timeouts, 429 and 5xx. Exponential backoff with full jitter, at most 5 tries. Never retry a 4xx other than 429. | A fake server returns 503 twice then 200: one result, three calls. |
| Idempotency keys | Send one key per logical action on every write that the vendor supports it for. Reuse the same key on retries. | Two retries of one create send the same key. |
| Rate limits | Read the vendor's rate-limit headers. Wait until the reset time when the remaining count is zero. Honour `Retry-After`. | A 429 with `Retry-After: 2` waits at least 2 seconds. |
| Pagination | Follow the vendor's cursor or next link until it is empty. Cap the page count so a loop cannot run forever. | A fake three-page list returns every item once. |
| Errors | Map vendor errors to your own error types. Keep the vendor's request id in the log. | A vendor 400 becomes a typed error with the request id. |

## Inbound webhooks

What each sender signs, waits for and repeats: `webhook-senders.md`. Prove the route with `scripts/webhook_probe.py`: it sends the
forged, old, repeated and simultaneous events. Two things it cannot send:

| Rule | Test the builder writes |
|---|---|
| After the last try of your own queue, the event goes to a list a person reads | A job that always fails lands in that list |
| Events come in any order | An "updated" event before "created" still ends in the right state |

## Before you start

- Read the vendor's current docs for auth, limits, signing and retries. Label each claim proven, documented or untested.
- Use the vendor's sandbox or test mode. Never point a test at live customer data.
- Keep one adapter module per vendor so it can be replaced.

## Sign-in and hosted checkout traps

- **One client-auth method.** With HTTP Basic, do not also send `client_id` in the body. Strict identity
  providers answer 401 and lenient ones hide the bug, so make the test provider strict.
- **Prove on the real service.** A mock that accepts anything is not proof. Sign in once per provider on the real
  service and record the evidence line.
- **Overlays per host.** A hosted payment overlay on a new subdomain is refused until the provider approves that host
  (key `approved_hosts`). A "closed before payment" event also fires on errors, so do not read it as a user cancel.
- **Live means seen.** Checkout is live only after a real overlay opened on the exact production host.
