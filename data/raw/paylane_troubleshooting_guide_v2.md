---
source: paylane_troubleshooting_guide_v2.md
doc_type: troubleshooting
last_updated: 2026-03-05
access_level: public
---

# Troubleshooting PayLane Errors

This guide helps you work out what an error means and what to do about it. Every PayLane API error carries a code in the form `PL-xxxx`. Find your code below, read the cause, and follow the steps under it.

If you are still stuck after trying the steps, contact support. Please send the exact error code and the time the error happened.

## Before you start

Three quick checks solve a surprising number of problems:

- Are you using a live key against live mode, or a sandbox key against test mode? Mixing them up is the most common cause of authentication errors.
- Is your request body identical to what you intended to send? Logging it helps.
- Did your code wait for a response? PayLane closes requests that run longer than 25 seconds, so very slow network paths can look like random failures.

## Errors by category

### Authentication

#### PL-1001 invalid_api_key (HTTP 401)

**Cause:** The key is missing, malformed or not recognized.

**What to do:**

1. Open Dashboard → Developers → API Keys and copy the key again.
2. Send it in the `Authorization` header as a bearer token.
3. Check for stray spaces or line breaks at the end of the key.

```http
GET /v2/charges HTTP/1.1
Authorization: Bearer YOUR_API_KEY
```

#### PL-1002 api_key_revoked (HTTP 401)

**Cause:** The key was deleted or rotated, so it no longer works.

**What to do:** Create a new key and update your server configuration. A revoked key can never be restored. Remember that an account can hold up to 10 API keys at a time, so you may need to remove an unused key before creating a new one.

### Limits and duplicates

#### PL-2001 rate_limit_exceeded (HTTP 429)

**Cause:** You sent more requests in a minute than your plan allows.

| Plan | Requests per minute |
|------|---------------------|
| Starter | 100 |
| Growth | 1,000 |
| Scale | 5,000 |

**What to do:** Wait for the number of seconds in the `Retry-After` header before trying again. Use exponential backoff for repeated retries. If you regularly reach your ceiling, consider moving to a higher plan.

#### PL-2002 idempotency_key_reused (HTTP 409)

**Cause:** You sent an idempotency key that was already used within the last 24 hours, but with different request parameters.

**What to do:** Generate a new, unique key for every distinct request. Only send the same key again when you are retrying an identical request, for example after a network error.

### Payment failures

#### PL-3001 card_declined (HTTP 402)

The customer's bank declined the card. Invite the customer to try another card, or to contact their bank.

#### PL-3002 insufficient_funds (HTTP 402)

The card or bank account does not have enough money for the charge. Ask the customer for a different payment method, or try again once funds are available.

#### PL-3003 amount_exceeds_limit (HTTP 422)

The amount is above the $25,000 maximum for a single transaction. You can split the payment into several smaller charges, or send an invoice.

### Webhooks

#### PL-4001 webhook_signature_invalid (HTTP 400)

**Cause:** The `PayLane-Signature` header does not match the payload.

**What to do:** Check the signature against the raw request body, using your webhook signing secret. Please do not parse and re-serialize the JSON before checking, as this changes the bytes and breaks the match.

#### What happens when your endpoint fails

When a delivery fails, PayLane tries again up to six times. The first wait is 30 seconds, and each wait after that is twice as long as the one before:

30 seconds, 60 seconds, 120 seconds, 240 seconds, 480 seconds and finally 960 seconds.

If all six retries fail, delivery stops. Repair your endpoint so that it answers with a success status quickly, and do any slow processing afterwards.

### Refunds

#### PL-4002 refund_window_expired (HTTP 422)

**Cause:** The charge is more than 30 days old, and refunds can only be issued within 30 days of the original charge.

**What to do:** You can send the money back to the customer outside PayLane with a manual payout. You can also contact support and ask whether a goodwill exception is possible.

When a refund is successful, the customer receives it on the original payment method after 5 to 10 business days.

### Payouts

#### PL-5001 payout_account_unverified (HTTP 403)

**Cause:** The bank account that receives your payouts has not passed verification.

**What to do:** Go to Dashboard → Payouts → Bank Accounts and complete the two micro-deposit check. Once it passes, payouts can run, and standard payouts arrive in 2 business days.

## Dashboard sign-in problems

- **Locked out after changing phones.** Two-factor authentication is required for all dashboard users and works only through an authenticator app. Text message codes are not available, so restore your authenticator app first.
- **Signed out unexpectedly.** The dashboard ends a session after 20 minutes of inactivity.

## Getting in touch

Email support is open Monday to Friday, 08:00 to 20:00 UTC, and we aim to answer within 8 hours. Growth and Scale customers can use live chat during those hours, and Scale customers have live chat at any time of day.
