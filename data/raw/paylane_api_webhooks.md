---
source: paylane_api_webhooks.md
doc_type: api
last_updated: 2026-02-24
access_level: public
---

# API Reference: Webhooks

PayLane sends an HTTP POST to your endpoint when something changes in your account.

## Payload

```json
{
  "type": "charge.succeeded",
  "created": "2026-02-24T10:15:00Z",
  "data": { "charge_id": "ch_example" }
}
```

## Signature

Each delivery carries a `PayLane-Signature` header. The value is an HMAC-SHA256 of the raw request body, made with your webhook signing secret.

### Verifying

```python
# compute over the raw bytes, not the parsed JSON
expected = hmac.new(secret, raw_body, hashlib.sha256).hexdigest()
if not hmac.compare_digest(expected, received):
    abort(400)
```

A mismatch corresponds to `PL-4001 webhook_signature_invalid`.

## Delivery and retries

A delivery is successful when the endpoint answers with a 2xx status. Any other outcome counts as a failure, and the delivery is attempted again.

| Property | Value |
|---|---|
| Retries | 6 |
| First wait | 30 seconds |
| Growth | doubles each attempt |
| Last wait | 960 seconds |

No further attempts are made after the final retry.

## Ordering and duplicates

Events can arrive out of order, and the same event can arrive more than once. Handlers must tolerate both.

## Test mode

Test and live webhooks are configured separately. An endpoint registered in test mode receives nothing from live mode.
