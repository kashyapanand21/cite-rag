---
source: paylane_howto_issue_refund.md
doc_type: how_to
last_updated: 2026-02-26
access_level: public
---

# How to refund a customer

You can refund a payment from the dashboard in about a minute.

## Before you start

- The charge must be no more than 30 days old.
- Decide whether to return the full amount or only a part.

## Steps

1. Open the payment in the dashboard.
2. Choose **Refund**.
3. Pick full or partial. For a partial refund, enter the amount.
4. Check the amount and confirm.

## What your customer sees

The money goes back to the card or bank account they paid with. It usually takes 5 to 10 business days to show up. If a customer says that the money has not arrived after two days, that is normal.

## What it costs you

The refund itself has no extra charge, but the original processing fee does not come back to you.

## If the refund button is missing

The charge is probably too old. The API shows the same problem as `PL-4002`. You can pay the customer back yourself outside PayLane, or ask support whether an exception is possible.

## Refund with the API

```bash
# partial refund
curl -X POST https://api.paylane.example/v2/refunds \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d charge_id=ch_example \
  -d amount=1500
```

## Related

- Refund Policy
- "How to respond to a dispute"
