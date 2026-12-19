---
source: paylane_internal_payout_holds.md
doc_type: internal_runbook
last_updated: 2026-03-03
access_level: internal
---

# Payout holds and verification resets

INTERNAL. Risk and support teams.

## Why a payout is held

A payout is held for manual review when a merchant's payouts for one day add up to more than $40,000. Reviews are finished within 1 business day. After that, the normal 2 business days apply.

## What to tell the merchant

"Your payout is being reviewed and we will update you by the next business day." Do not mention the amount that triggers a review.

## Failed micro-deposit checks

After 3 wrong attempts, the bank account is locked and the merchant keeps seeing `PL-5001`.

### To reset

1. Verify the account owner by email.
2. Remove the bank account.
3. Ask the owner to add it again.
4. New micro-deposits are sent.

### Do not

- Do not read the deposit amounts to the merchant.
- Do not mark an account as verified by hand.

## Related

Public explanation: "Troubleshooting PayLane Errors", section on PL-5001.
