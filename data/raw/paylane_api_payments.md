---
source: paylane_api_payments.md
doc_type: api
last_updated: 2026-02-24
access_level: public
---

# API Reference: Payments

This page covers charges and refunds. See "API Reference: Errors" for the complete error list.

## Create a charge

`POST /v2/charges`

### Parameters

| Name | Required | Description |
|---|---|---|
| amount | yes | Amount in the smallest currency unit |
| currency | yes | `usd`, `eur` or `gbp` |
| payment_method | yes | `card`, `ach_debit` or `sepa_debit` |
| description | no | Free text shown on the receipt |

### Example

```json
{
  "amount": 4500,
  "currency": "usd",
  "payment_method": "card"
}
```

### Limits

The largest single transaction is $25,000. Anything above it is rejected with `PL-3003`, and no money moves.

## Idempotency

Send an `Idempotency-Key` header with every request that creates something. If the connection drops, you can repeat the request with the same key and the customer is charged once.

- A key is remembered for 24 hours.
- Repeating the same key with the same parameters returns the original result.
- Repeating the same key with different parameters returns `PL-2002`.

## Refund a charge

`POST /v2/refunds`

### Parameters

| Name | Required | Description |
|---|---|---|
| charge_id | yes | The charge to refund |
| amount | no | Leave empty for a full refund |

### Limits

A charge can be refunded up to 30 days after it was made. Later requests return `PL-4002`. Partial refunds are allowed.

## Declines

A declined card returns `PL-3001`. A card or bank account without enough money returns `PL-3002`. Both use HTTP 402. Do not retry a declined card automatically.

## Timeouts

A request that runs for more than 25 seconds is closed. The charge may still have been created, so repeat the request with the **same** idempotency key instead of a new one.
