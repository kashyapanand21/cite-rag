---
source: paylane_api_errors.md
doc_type: api
last_updated: 2026-02-24
access_level: public
---

# API Reference: Errors

Every error response has the same shape.

```json
{
  "error": {
    "code": "PL-3001",
    "name": "card_declined",
    "message": "The issuing bank declined the card."
  }
}
```

## Full list

| Code | Name | HTTP | Meaning |
|---|---|---|---|
| PL-1001 | invalid_api_key | 401 | The API key is missing, malformed or unknown |
| PL-1002 | api_key_revoked | 401 | The key was deleted or rotated |
| PL-2001 | rate_limit_exceeded | 429 | Too many requests in one minute for the plan |
| PL-2002 | idempotency_key_reused | 409 | Same key, different parameters, within 24 hours |
| PL-3001 | card_declined | 402 | The issuing bank declined the card |
| PL-3002 | insufficient_funds | 402 | Not enough money for the charge |
| PL-3003 | amount_exceeds_limit | 422 | Above the $25,000 single-transaction maximum |
| PL-4001 | webhook_signature_invalid | 400 | The signature header does not match the payload |
| PL-4002 | refund_window_expired | 422 | The charge is older than 30 days |
| PL-5001 | payout_account_unverified | 403 | The payout bank account is not verified |

## Which errors are safe to retry

| Code | Retry? |
|---|---|
| PL-2001 | Yes, after the time in `Retry-After` |
| PL-3002 | Later, once funds are available |
| All others | No. Fix the cause first |

## Reading the numbers

The first digit groups the errors: 1 is authentication, 2 is request handling, 3 is payments, 4 is webhooks and refunds, and 5 is payouts.

## Handling errors in code

Match on `code`, not on `message`. Messages may be reworded at any time.

## Fixes

Step-by-step fixes are in the Troubleshooting Guide.
