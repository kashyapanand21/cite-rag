---
source: paylane_release_notes.md
doc_type: release_notes
last_updated: 2026-02-17
access_level: public
---

# PayLane Release Notes

This page lists the changes shipped in each PayLane release, newest first. Release dates are given in ISO format. Customers are encouraged to review each release before upgrading their integrations.

## Version 2.1 (2026-02-17)

Version 2.1 focuses on dispute handling and on speed. It is the current release.

### New

- **Dispute evidence upload.** Merchants can now attach evidence to a dispute directly from the dashboard. Evidence must be submitted within 7 days of the dispute notice.

### Improved

- **Faster payouts.** The standard payout time is now 2 business days, down from 5 business days.
- **Shorter API timeout.** API requests now time out after 25 seconds, shortened from 30 seconds. Clients that set their own timeouts should make sure they allow at least this long.

### Upgrade guidance

No code changes are required to adopt version 2.1. Existing integrations will continue to work. Teams that depend on specific timing, such as reconciliation jobs, should review the new payout and timeout figures above.

### Version 2.1 at a glance

| Area | Detail |
|------|--------|
| Disputes | Evidence upload added to the dashboard; 7-day evidence deadline from the dispute notice |
| Payouts | Standard payout time of 2 business days |
| API | 25-second request timeout |

### Dispute evidence upload in more detail

When a dispute notice arrives, the dashboard now shows an evidence panel on the dispute page. Merchants can attach supporting documents there, such as invoices, receipts and correspondence with the customer. Because the deadline runs from the date of the dispute notice, we recommend preparing evidence as early as possible rather than waiting for the final days.

## Version 2.0 (2025-05-06)

Version 2.0 was the largest release since launch. It added several features for growing teams.

### New

- **SEPA debits.** Merchants can now accept SEPA bank debits in addition to ACH.
- **Team roles.** Three roles are available: Admin, Developer and Viewer. Seat counts depend on the plan.
- **Subscriptions.** Recurring billing is now supported.
- **PHP SDK.** The official SDKs now cover Python, Node.js and PHP.

### Improved

- **Refund window extended.** The refund window was extended from 14 days to 30 days after the original charge.
- **Growth rate limit raised.** The Growth plan limit was raised from 600 to 1,000 requests per minute.

### Reference: current limits by plan

| Plan | Requests per minute |
|------|---------------------|
| Starter | 100 |
| Growth | 1,000 |
| Scale | 5,000 |

## Version 1.1 (2024-09-24)

Version 1.1 added a second bank payment method and a second official SDK.

### New

- **ACH debits.** US bank debits are now supported.
- **Node.js SDK.** An official Node.js SDK is available.

### Improved

- **Webhook retries.** The number of retries for failed webhook deliveries was increased from 3 to 6. Failed deliveries are now retried 6 times, up from 3 retries, with a wait that starts at 30 seconds and doubles on each attempt.

Example retry schedule:

```text
attempt 1 -> wait 30s
attempt 2 -> wait 60s
attempt 3 -> wait 120s
attempt 4 -> wait 240s
attempt 5 -> wait 480s
attempt 6 -> wait 960s
```

## Version 1.0 (2024-03-12)

The initial launch of PayLane.

### Included at launch

- Card payments
- Invoicing
- A basic dashboard
- The Python SDK

## Notes on recent upgrades

This section repeats some guidance for convenience. Before upgrading, please read the notes for the version you are moving to. Before upgrading, please also check your integration against the release you are moving to. When upgrading, review the release notes first, and then review them again for any version you skipped. Upgrading is easiest when each release has been read. If you skipped a release, read its notes before you upgrade.

## Related pages

- API Reference: full endpoint and error code listings
- Help Center: how-to articles for refunds, payouts and disputes
- Support: email Monday to Friday, 08:00 to 20:00 UTC, with a first response target of 8 hours
