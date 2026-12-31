# What each sender signs, how long it waits, what it does after a failure

Read on 31 December 2026 on each sender's own pages. Open the link again before you rely on a number.

| Sender | Header | What is signed (HMAC-SHA256) | Waits | After a failure | The id to keep |
|---|---|---|---|---|---|
| [Stripe](https://docs.stripe.com/webhooks.md) | `Stripe-Signature: t=..,v1=..` | `t` + `.` + raw body, hex | "quickly", no number given | live: up to 3 days. Sandbox: 3 tries in a few hours | `id` of the event |
| [Paddle](https://developer.paddle.com/webhooks/about/signature-verification/) | `Paddle-Signature: ts=..;h1=..` | `ts` + `:` + raw body, hex | [5 seconds](https://developer.paddle.com/webhooks/about/respond-to-webhooks/) | live: up to 60 tries in about 2 days. Sandbox: 3 | `event_id` |
| [GitHub](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries) | `X-Hub-Signature-256: sha256=..` | raw body, hex. **No time in it** | [10 seconds](https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks) | [**nothing is sent again by itself**](https://docs.github.com/en/webhooks/using-webhooks/handling-failed-webhook-deliveries) | `X-GitHub-Delivery`, the same after a manual resend |
| [Slack](https://docs.slack.dev/authentication/verifying-requests-from-slack/) | `X-Slack-Signature: v0=..` and `X-Slack-Request-Timestamp` | `v0:` + time + `:` + raw body, hex | [3 seconds](https://docs.slack.dev/apis/events-api/) | 3 tries: at once, after 1 minute, after 5 minutes | `event_id` |
| [Shopify](https://shopify.dev/docs/apps/build/webhooks/verify-deliveries) | `X-Shopify-Hmac-Sha256` | raw body, **base64**. No time in it | [5 seconds](https://shopify.dev/docs/apps/build/webhooks/troubleshoot) | 8 tries in 4 hours, then the **subscription is removed** | `X-Shopify-Webhook-Id` |
| [Lemon Squeezy](https://docs.lemonsqueezy.com/help/webhooks/signing-requests) | `X-Signature` | raw body, hex. No time in it | no number given | up to [2 more tries](https://docs.lemonsqueezy.com/guides/developer-guide/webhooks) | none documented: use the order's own id |
| [Standard Webhooks](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md) | `webhook-id`, `webhook-timestamp`, `webhook-signature: v1,..` | id + `.` + time + `.` + raw body, base64. Key: the part after `whsec_`, base64-decoded | set by the sender | set by the sender | `webhook-id` |

## Four things that catch people

1. **Raw body.** The signature covers the bytes as sent. A JSON parser that runs first rewrites them. Express: put the webhook
   route before `express.json()`. Next.js App Router: `await request.text()`. Flask: `request.get_data()`. FastAPI:
   `await request.body()`. Django: `request.body`. Laravel: `$request->getContent()`. Then parse what you checked.
2. **Stripe's header has more entries than two.** It may carry several `v1` (while a secret is changed), a `v0` and entries for
   debugging. Accept if any `v1` fits. Ignore the rest.
3. **Paddle's own libraries accept only 5 seconds of age.** A clock that runs behind refuses everything. Let the server's clock
   set itself over the network. Stripe's libraries and Slack's guide use 5 minutes.
4. **Keep the ids longer than the sender tries.** Three days for Stripe, two for Paddle. We keep them for 30 (our rule of thumb).
   GitHub, Shopify and Lemon Squeezy sign no time: an old copy is only stopped by its id, so keep those for good.

## One transaction, two lines

The database decides, not a look before:

```sql
create table webhook_seen (id text primary key, seen_at timestamp default current_timestamp);
-- in ONE transaction with the work:
insert into webhook_seen (id) values ($1) on conflict do nothing;   -- 0 rows: known, answer 200 and stop
```

If the work needs longer than the sender waits, put a job in the same transaction and do it after the answer. A mail or a call to
another service cannot be rolled back: give it the event id as its idempotency key.

## Lost events

No sender is a backup. Once a day ask its API for the last day's events or paid orders and compare with your table. That finds
what GitHub never sent again and what Shopify stopped sending. Out of order: fetch the object from the API and store what it says
now, do not trust the order in which events came in.
