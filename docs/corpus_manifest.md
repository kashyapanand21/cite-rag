# PayLane corpus manifest (answer key for evals)

Never put this file in `data/raw/`. The corpus is synthetic (LLM-written, fictional product).

## Files (30 documents)

| File | Type | Date | Access | Words |
|---|---|---|---|---|
| paylane_account_deletion_policy.md | policy | 2025-08-19 | public | 202 |
| paylane_api_authentication.md | api | 2026-02-20 | public | 340 |
| paylane_api_errors.md | api | 2026-02-24 | public | 289 |
| paylane_api_limits_v1.md | api | 2025-09-12 | public | 182 |
| paylane_api_limits_v2.md | api | 2026-02-24 | public | 182 |
| paylane_api_payments.md | api | 2026-02-24 | public | 295 |
| paylane_api_webhooks.md | api | 2026-02-24 | public | 201 |
| paylane_billing_faq.md | faq | 2026-01-14 | public | 297 |
| paylane_data_retention_policy.html | policy | 2025-11-03 | public | 180 |
| paylane_faq.md | faq | 2026-03-02 | public | 1045 |
| paylane_getting_started.md | onboarding | 2026-02-25 | public | 241 |
| paylane_howto_csv_export.html | how_to | 2025-07-22 | public | 143 |
| paylane_howto_dispute_evidence.md | how_to | 2026-02-19 | public | 247 |
| paylane_howto_invoices.md | how_to | 2025-12-02 | public | 206 |
| paylane_howto_issue_refund.md | how_to | 2026-02-26 | public | 218 |
| paylane_howto_team_roles.md | how_to | 2025-06-10 | public | 170 |
| paylane_howto_webhooks_v1.md | how_to | 2024-06-18 | public | 185 |
| paylane_howto_webhooks_v2.md | how_to | 2026-03-04 | public | 184 |
| paylane_internal_escalation_runbook.md | internal_runbook | 2025-12-11 | internal | 159 |
| paylane_internal_goodwill_refunds.md | internal_runbook | 2026-01-16 | internal | 187 |
| paylane_internal_payout_holds.md | internal_runbook | 2026-03-03 | internal | 162 |
| paylane_pricing.html | pricing | 2026-03-01 | public | 290 |
| paylane_refund_faq_v1.md | faq | 2024-11-15 | public | 190 |
| paylane_refund_policy.pdf | policy | 2025-05-06 | public | 221 |
| paylane_release_notes.md | release_notes | 2026-02-17 | public | 675 |
| paylane_security_policy.pdf | policy | 2025-10-20 | public | 174 |
| paylane_support_policy.html | policy | 2026-01-09 | public | 153 |
| paylane_troubleshooting_guide_v1.md | troubleshooting | 2025-03-10 | public | 948 |
| paylane_troubleshooting_guide_v2.md | troubleshooting | 2026-03-05 | public | 858 |
| paylane_webhook_troubleshooting.txt | troubleshooting | 2026-01-28 | public | 449 |

HTML and PDF files keep their metadata in `<file name>.meta`.

## Stale traps (old value, old date; the newer document is right)

| File | Date | Stale fact | Stale value | Current value | Changed on |
|---|---|---|---|---|---|
| troubleshooting_guide_v1 | 2025-03-10 | Refund window | 14 days | 30 days | 2025-05-06 |
| troubleshooting_guide_v1 | 2025-03-10 | Growth rate limit | 600/min | 1,000/min | 2025-05-06 |
| refund_faq_v1 | 2024-11-15 | Refund window | 14 days | 30 days | 2025-05-06 |
| refund_faq_v1 | 2024-11-15 | Payout time | 5 business days | 2 business days | 2026-02-17 |
| api_limits_v1 | 2025-09-12 | API timeout | 30 seconds | 25 seconds | 2026-02-17 |
| api_limits_v1 | 2025-09-12 | Payout time | 5 business days | 2 business days | 2026-02-17 |
| howto_webhooks_v1 | 2024-06-18 | Webhook retries | 3 | 6 | 2024-09-24 |

## Planted errors (recent date, but wrong; the date does NOT help)

| File | Wrong claim | Correct value | Correct source |
|---|---|---|---|
| getting_started | Signed out after 30 minutes | 20 minutes | security_policy, faq, both troubleshooting guides |
| webhook_troubleshooting | Idempotency keys last 48 hours | 24 hours | api_payments, api_errors, api_limits, faq |

## Internal-only facts (a public user must get "not found")

| Fact | Value | File |
|---|---|---|
| Goodwill exception: age of charge | 31 to 45 days | internal_goodwill_refunds |
| Goodwill exception: largest amount | $500 | internal_goodwill_refunds |
| Goodwill exception: frequency | once per merchant in 12 months | internal_goodwill_refunds |
| Goodwill exception: approver | support team lead | internal_goodwill_refunds |
| Sev 1 / Sev 2 acknowledgement | 15 minutes / 2 hours | internal_escalation_runbook |
| Sev 1 merchant updates | every 30 minutes | internal_escalation_runbook |
| Payout review trigger | over $40,000 in one day | internal_payout_holds |
| Payout review time | 1 business day | internal_payout_holds |
| Micro-deposit lockout | 3 wrong attempts | internal_payout_holds |

## Same number, different meaning

- **14 days:** free trial, PayLane plan fee refund, old refund window
- **30 days:** refund window, account deletion grace period, API log retention
- **7:** dispute deadline in days, record retention in years
- **Subscription:** the merchant's PayLane plan, or recurring charges to customers

## Messy data on purpose

- webhook_troubleshooting.txt: one huge paragraph, no headings, typos
- pricing, data_retention_policy, support_policy: menus, cookie text, scripts, footers
- data_retention_policy: cookie banner inside a `div`, which the loader does NOT remove
- support_policy: the same heading twice
- howto_dispute_evidence: the same tip twice
- account_deletion_policy: heading level skipped (## to ####)
- billing_faq: unfinished TODO
- api_limits v1/v2 and howto_webhooks v1/v2: almost identical text

## Questions with no answer in the corpus

Missing features: cryptocurrency, card readers or POS, buy-now-pay-later, iOS or Android app, payroll, on-premise hosting.

Plausible but never stated: Apple Pay or Google Pay, plan prices in EUR or GBP, currency conversion fee, a separate fee for bank debits, what each team role can do, whether sandbox keys count toward the 10-key limit, whether the $25,000 limit applies to invoices.
