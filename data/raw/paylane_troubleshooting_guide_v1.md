---
source: paylane_troubleshooting_guide_v1.md
doc_type: troubleshooting
last_updated: 2025-03-10
access_level: public
---

# PayLane Troubleshooting Guide

Short on purpose. If it's broken, find the code, do the fix, move on.

## How to use this

1. Grab the error code from the response body (`PL-xxxx`).
2. Find it below.
3. Do the fix.
4. Still broken? Email support. Include the request ID.

For anything about invoices or plan changes, see the Billing guide. This doc doesn't cover it.

## Quick reference

| Code | HTTP | Name | One-line fix |
|------|------|------|--------------|
| PL-1001 | 401 | invalid_api_key | Re-copy the key |
| PL-1002 | 401 | api_key_revoked | Make a new key |
| PL-2001 | 429 | rate_limit_exceeded | Back off or upgrade |
| PL-2002 | 409 | idempotency_key_reused | New key per request |
| PL-3001 | 402 | card_declined | Different card |
| PL-3002 | 402 | insufficient_funds | Different method |
| PL-3003 | 422 | amount_exceeds_limit | Split or invoice |
| PL-4001 | 400 | webhook_signature_invalid | Use raw body |
| PL-4002 | 422 | refund_window_expired | See refunds below |
| PL-5001 | 403 | payout_account_unverified | Finish micro-deposits |

## Auth errors

### PL-1001 invalid_api_key (401)

The key is missing, malformed or unknown. Usually a copy-paste problem. Typical causes: trailing whitespace, a test key used against live, or the header was never sent.

Get the key again from Dashboard → Developers → API Keys. Send it like this:

```bash
curl https://api.paylane.example/v2/charges \
  -H "Authorization: Bearer YOUR_API_KEY"
```

Do not put the key in the URL. Do not log it.

### PL-1002 api_key_revoked (401)

Someone deleted or rotated the key. It is gone. Revoked keys cannot be restored. Create a new one and update the server config. Then redeploy. Yes, really, redeploy. Half the tickets here are people who changed the env var and forgot to restart.

## Rate limits

### PL-2001 rate_limit_exceeded (429)

You went over your plan's requests per minute. Per plan, that is 100 on Starter, 600 on Growth and 5,000 on Scale.

Fix, in order:

1. Read the `Retry-After` header and wait that long.
2. Use exponential backoff. Don't hammer.
3. Cache what you can. Stop polling for things webhooks already tell you.
4. If you still hit the ceiling, upgrade the plan.

Do not retry in a tight loop. It makes it worse.

## Idempotency

### PL-2002 idempotency_key_reused (409)

Same idempotency key, different parameters, inside 24 hours. The API refuses because it can't tell which request you meant.

Fix: one unique key per distinct request. A UUID is fine. Reuse a key only when retrying the exact same request. Keys stop counting after a day, so an old key will not trigger this, but don't rely on that.

## Payment errors

### PL-3001 card_declined (402)

The bank said no. Nothing we can do about it. Ask the customer to try another card or call their bank.

### PL-3002 insufficient_funds (402)

Not enough money on the card or bank account. Ask for a different payment method. Or retry later when the funds are there.

### PL-3003 amount_exceeds_limit (422)

The charge is above the single-transaction maximum of $25,000. Split it into several charges or send an invoice. Invoice is usually cleaner.

## Webhooks

### PL-4001 webhook_signature_invalid (400)

The `PayLane-Signature` header does not match the payload. Nine times out of ten it is the JSON being parsed and re-serialized before verification. Don't. Verify against the raw request body with your webhook signing secret.

```python
# Wrong: body was already parsed
payload = json.dumps(request.json)

# Right: use the bytes exactly as received
payload = request.get_data()
```

Signatures use HMAC-SHA256.

### Failed deliveries and retries

If your endpoint fails, PayLane retries. It tries 6 times. The wait starts at 30 seconds and doubles each time:

| Attempt | Wait |
|---------|------|
| 1 | 30s |
| 2 | 60s |
| 3 | 120s |
| 4 | 240s |
| 5 | 480s |
| 6 | 960s |

After the sixth, we stop. Fix your endpoint. Return a 2xx fast. Do the heavy work after you respond.

### Retries, again

To repeat because people skip it: webhook retries happen 6 times. Backoff begins at 30 seconds and doubles. If your handler is slow, you will get duplicate deliveries, so make handlers safe to run twice. Return a 2xx quickly and process later.

## Refunds

### PL-4002 refund_window_expired (422)

The charge is older than the refund window. Refunds can be issued within 14 days of the original charge, and that is a hard stop in the API.

Options:

- Send the money back outside PayLane with a manual payout.
- Contact support and ask for a goodwill exception. No promises.

Refunds that do go through reach the customer in 5 to 10 business days. Our fee is not returned.

## Payouts

### PL-5001 payout_account_unverified (403)

The bank account for payouts has not passed verification. Go to Dashboard → Payouts → Bank Accounts and finish the two micro-deposit check. Wait for the small deposits, then enter the amounts. Payouts will not run until this is done.

## Other things that come up

- **Locked out of the dashboard.** Two-factor is mandatory and it is authenticator app only. No text message codes. Fix the authenticator, not the account.
- **Logged out randomly.** Sessions end after 20 minutes of inactivity. Not a bug.
- **Too many keys.** An account can hold 10 API keys. Delete the ones you don't use.

## Escalation

If none of this helps, email support. Hours are Monday to Friday, 08:00 to 20:00 UTC. Expect a first reply within 8 hours. Include the request ID and the exact error code. Without those it is guesswork.
