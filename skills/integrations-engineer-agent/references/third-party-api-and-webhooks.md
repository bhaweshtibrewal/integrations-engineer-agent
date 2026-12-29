# Third-party APIs and webhooks

Two halves: calls your product makes out to another service, and events another service sends in. Each rule has a
test the builder writes.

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

| Rule | How | Test the builder writes |
|---|---|---|
| Signature first | Check the signature over the raw body before you parse it. Use a constant-time compare. | A body with one changed byte is refused with 401. |
| Replay window | Refuse events whose signed timestamp is older than 5 minutes. | An event signed 10 minutes ago is refused. |
| Dedupe | Store each event id. A repeat id returns 2xx and does nothing. | The same event sent twice changes state once. |
| Fast 2xx, then queue | Return 2xx within a second, then process from a queue. | The handler returns before the slow job finishes. |
| Dead-letter list | After the last retry, move the event to a dead-letter list with its error. Someone reviews it. | A job that always fails lands in the dead-letter list. |
| Order | Do not assume events arrive in order. Read the current object from the vendor API when order matters. | An "updated" event before "created" still ends in the right state. |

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
