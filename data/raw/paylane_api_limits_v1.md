---
source: paylane_api_limits_v1.md
doc_type: api
last_updated: 2025-09-12
access_level: public
---

# API Reference: Limits and Timeouts

Current limits for the PayLane API. Build your client around these values.

## Request limits

| Plan | Requests per minute |
|---|---|
| Starter | 100 |
| Growth | 1,000 |
| Scale | 5,000 |

Requests over the limit return HTTP 429 with code `PL-2001`. The `Retry-After` header gives the number of seconds to wait.

## Request timeout

The API closes any request that takes longer than 30 seconds. Set your client timeout to a slightly higher value so that the server response is always received.

```python
# must be longer than the server's 30 seconds
client = paylane.Client(timeout=35)
```

## Other limits

| Item | Limit |
|---|---|
| Single transaction | $25,000 |
| API keys per account | 10 |
| Idempotency key lifetime | 24 hours |

## Payout timing

Standard payouts arrive 5 business days after they are created. Plan reconciliation jobs around this figure.

## Good practice

- Back off exponentially after a 429.
- Spread batch jobs over several minutes.
- Use webhooks instead of polling.
