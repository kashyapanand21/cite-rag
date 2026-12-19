"""Write the 30 PayLane test documents and their answer key.

Run once from the main project folder:  python make_corpus.py
Needs no packages. Files that already exist are left alone.
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent

TEXT_FILES = {}
PDF_FILES = {}

TEXT_FILES["data/raw/paylane_account_deletion_policy.md"] = r'''
---
source: paylane_account_deletion_policy.md
doc_type: policy
last_updated: 2025-08-19
access_level: public
---

# Account Deletion Policy

## 1. Who may request deletion

Only the account owner may request deletion of a PayLane account.

## 2. Conditions

Deletion cannot begin until both conditions are met:

- (a) the account balance is zero; and
- (b) there are no open disputes.

## 3. How to request deletion

The request is made in the dashboard under Settings, in the section called Danger Zone. Requests by email are not accepted.

## 4. Grace period

A period of 30 days follows the request. During this period the owner may reactivate the account, and nothing is lost.

## 5. Permanent deletion

When the grace period ends, personal and business data is permanently deleted. It cannot be recovered by the owner or by PayLane.

## 6. Records that are kept

Certain transaction records must be kept to comply with financial regulations. These records are anonymized and kept for 7 years.

## 7. Before you delete

#### Recommended steps

1. Export your transactions as CSV.
2. Wait for outstanding payouts to arrive.
3. Resolve open disputes.
4. Revoke your API keys.

## 8. Relationship to other policies

Where this policy and the Data Retention Policy both apply, they should be read together.
'''

TEXT_FILES["data/raw/paylane_api_authentication.md"] = r'''
---
source: paylane_api_authentication.md
doc_type: api
last_updated: 2026-02-20
access_level: public
---

# API Reference: Authentication

All requests to the PayLane API are authenticated with an API key. Requests without a valid key are rejected before any other processing takes place.

## Sending the key

Pass the key as a bearer token in the `Authorization` header.

```bash
# list recent charges
curl https://api.paylane.example/v2/charges \
  -H "Authorization: Bearer YOUR_API_KEY"
```

Keys are accepted in the header only. They are not read from the query string or the request body.

## Key types

| Type | Mode | Moves real money |
|---|---|---|
| Sandbox key | Test mode | No |
| Live key | Live mode | Yes |

A sandbox key does not work in live mode, and a live key does not work in test mode. Either mistake returns `PL-1001`.

## Managing keys

Keys are created and deleted under Dashboard → Developers → API Keys.

### Limits

An account can hold a maximum of 10 API keys.

### Rotation

To rotate a key without downtime:

1. Create a new key.
2. Deploy the new key to your servers.
3. Confirm that requests succeed with the new key.
4. Delete the old key.

If the account is already at the maximum, remove an unused key before step 1.

### Revocation

Deleting a key revokes it immediately. A revoked key cannot be restored, and requests that use it fail with `PL-1002`.

## Authentication errors

| Code | HTTP | Name |
|---|---|---|
| PL-1001 | 401 | invalid_api_key |
| PL-1002 | 401 | api_key_revoked |

## Security recommendations

- Store keys in environment variables or a secrets manager.
- Never commit keys to source control.
- Never place a live key in browser or client-side code.
- Give each service its own key, so that one can be rotated without affecting the others.

## SDKs

The official SDKs for Python, Node.js and PHP add the header for you. Set the key once when the client is created.

```python
# the client reads the key from the environment
client = paylane.Client(api_key=os.environ["PAYLANE_API_KEY"])
```
'''

TEXT_FILES["data/raw/paylane_api_errors.md"] = r'''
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
'''

TEXT_FILES["data/raw/paylane_api_limits_v1.md"] = r'''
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
'''

TEXT_FILES["data/raw/paylane_api_limits_v2.md"] = r'''
---
source: paylane_api_limits_v2.md
doc_type: api
last_updated: 2026-02-24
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

The API closes any request that takes longer than 25 seconds. Set your client timeout to a slightly higher value so that the server response is always received.

```python
# must be longer than the server's 25 seconds
client = paylane.Client(timeout=30)
```

## Other limits

| Item | Limit |
|---|---|
| Single transaction | $25,000 |
| API keys per account | 10 |
| Idempotency key lifetime | 24 hours |

## Payout timing

Standard payouts arrive 2 business days after they are created. Plan reconciliation jobs around this figure.

## Good practice

- Back off exponentially after a 429.
- Spread batch jobs over several minutes.
- Use webhooks instead of polling.
'''

TEXT_FILES["data/raw/paylane_api_payments.md"] = r'''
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
'''

TEXT_FILES["data/raw/paylane_api_webhooks.md"] = r'''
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
'''

TEXT_FILES["data/raw/paylane_billing_faq.md"] = r'''
---
source: paylane_billing_faq.md
doc_type: faq
last_updated: 2026-01-14
access_level: public
---

# Billing FAQ

Questions about what **you** pay PayLane. For charging *your* customers, see the main FAQ.

## My PayLane plan

### How do I change plans?

You can move between Starter, Growth and Scale whenever you need to. Seats and request limits follow the new plan.

### What does annual billing cost?

Ten months' worth of the monthly price:

- Starter: $190
- Growth: $790
- Scale: $2,490

### Can I get my plan fee back?

Only once, and only early. Your PayLane subscription fee is refundable within 14 days of your first purchase. Renewals and later purchases are not refundable.

This is not the same as refunding a customer. Customer refunds have their own window, and you will find it in the refund policy.

### Do I pay during the trial?

No. The trial lasts 14 days, needs no card and includes the Growth features.

## Fees

### What is the fee per transaction?

It depends on your plan: 2.9% + $0.30 on Starter, 2.5% + $0.25 on Growth, 2.2% + $0.20 on Scale.

### If I refund a customer, do I get the fee back?

No. PayLane's processing fee stays with PayLane, for full and partial refunds.

## Subscriptions: which one do you mean?

People use this word for two things.

1. **Your PayLane subscription** is the plan you pay us for.
2. **Customer subscriptions** are recurring charges that you set up for your own customers.

Cancelling one does nothing to the other.

## Invoices

### Where are the invoices for my plan?

In the dashboard. These are separate from the invoices that you send to customers.

### How long are invoice records kept?

Seven years.

## Still stuck?

Email us, Monday to Friday, 08:00-20:00 UTC. TODO: add link to the contact form here
'''

TEXT_FILES["data/raw/paylane_data_retention_policy.html"] = r'''
<html><head><title>Data Retention Policy</title></head><body>
<nav>Legal | Privacy | Terms</nav>
<div class="banner"><p>We use cookies to improve your experience.</p></div>
<h1>Data Retention Policy</h1>
<p>This policy describes how long PayLane keeps different kinds of data, and why.</p>
<h2>Retention periods</h2>
<table>
<tr><th>Data</th><th>Kept for</th></tr>
<tr><td>Transaction records</td><td>7 years</td></tr>
<tr><td>Invoice records</td><td>7 years</td></tr>
<tr><td>API request logs</td><td>30 days</td></tr>
<tr><td>Dashboard audit logs</td><td>90 days</td></tr>
</table>
<h2>Why the periods differ</h2>
<p>Transaction and invoice records are kept to meet financial compliance duties. Logs are kept for a shorter time because they are used mainly for debugging and for security reviews.</p>
<h2>After an account is deleted</h2>
<p>Personal and business data is permanently deleted once the 30-day grace period ends. Transaction records needed for compliance stay for 7 years in anonymized form.</p>
<h2>Exporting before data expires</h2>
<p>Merchants who need API request logs for longer than 30 days should store their own copy. PayLane cannot recover logs that have expired.</p>
<h2>Changes to this policy</h2>
<p>We may update this policy. The date at the top shows the latest version.</p>
<footer>PayLane Legal</footer>
</body></html>
'''

TEXT_FILES["data/raw/paylane_data_retention_policy.html.meta"] = r'''
---
source: paylane_data_retention_policy.html
doc_type: policy
last_updated: 2025-11-03
access_level: public
---
'''

TEXT_FILES["data/raw/paylane_faq.md"] = r'''
---
source: paylane_faq.md
doc_type: faq
last_updated: 2026-03-02
access_level: public
---

# PayLane Frequently Asked Questions

Welcome to PayLane! We built PayLane so small businesses can get paid without a headache. Below are the questions we hear most often, answered in plain language. Can't find yours? Our support team is happy to help.

## Getting started

### What is PayLane?

PayLane is a payments API and web dashboard made for small businesses. You can accept card payments and bank debits in USD, EUR and GBP, send invoices, issue refunds, handle disputes and receive payouts, all from one friendly place. Our team is based in Lisbon, Portugal, and we are currently on version 2.1.

### Which plan is right for me?

We have three plans, and you can move between them as you grow.

| Plan | Monthly price | Per-transaction fee | Team seats | Support |
|------|---------------|---------------------|------------|---------|
| Starter | $19 | 2.9% + $0.30 | 2 | Email |
| Growth | $79 | 2.5% + $0.25 | 15 | Email and live chat |
| Scale | $249 | 2.2% + $0.20 | 50 | Email and live chat, plus 24/7 live chat |

If you are just starting out, Starter is a lovely place to begin. Busier teams usually pick Growth. Scale is for businesses that want round-the-clock chat coverage and the highest limits.

### Is there a free trial?

Yes! Every new account gets a 14-day free trial. No card is required, and you get to try everything in the Growth plan while you explore.

### Do you offer annual billing?

We do. Pay annually and you only pay for ten months while getting twelve. That works out to $190 a year for Starter, $790 for Growth and $2,490 for Scale.

## Payments and payouts

### Which currencies and payment methods can I accept?

You can accept card payments and bank debits (ACH and SEPA) in US dollars, euros and British pounds. Recurring subscriptions are supported too, so regular customers can be billed automatically.

### Is there a limit on how much I can charge?

A single transaction can be up to $25,000. If you need to collect more than that, you can split the payment into several charges or send your customer an invoice instead.

### How fast do I get my money?

Standard payouts arrive in 2 business days. Before your first payout, your bank account has to pass verification, which takes a small two-step micro-deposit check in the dashboard.

### How do refunds work?

You can refund a customer in full or in part, as long as you do it within 30 days of the original charge. You start the refund yourself from the dashboard, and the money goes back to the customer's original payment method. Customers usually see it within 5 to 10 business days. Please note that PayLane keeps its own processing fee when a refund is made.

### What if a customer opens a dispute?

Don't panic! You can upload your evidence right in the dashboard. You have 7 days from the dispute notice to submit it, so we suggest gathering receipts, invoices and any customer messages as soon as you can.

## Using the API

### Are there rate limits?

Yes, and they depend on your plan. Starter allows 100 requests per minute, Growth allows 1,000 and Scale allows 5,000. If you go over, you will receive a 429 response. Limits may vary depending on various factors, so it is a good idea to build in some retry logic.

### What are idempotency keys?

An idempotency key lets you safely retry a request without accidentally charging a customer twice. Each key is valid for 24 hours. If you reuse the same key with different request details inside that window, you will get an error, so please generate a fresh key for every distinct request.

### Which SDKs do you offer?

We offer official SDKs for Python, Node.js and PHP. There is also a test mode with sandbox API keys, so you can try everything out without touching real money.

### What is the difference between test mode and live mode?

In test mode you use sandbox keys and fake payments. Nothing is charged and nothing is paid out. When you are ready to go live, switch to your live keys. Keep in mind that test and live data are kept separate, so you will need to set up your webhooks again for live mode.

## Your account and team

### How do team roles work?

PayLane has three team roles: Admin, Developer and Viewer. How many people you can invite depends on your plan's seat count.

### How secure is my account?

Security is a big deal for us. PayLane is PCI DSS Level 1 certified, and your data is encrypted both in transit and at rest. Two-factor authentication is required for every dashboard user, and it works through an authenticator app. For your own safety, the dashboard will sign you out after 20 minutes of inactivity.

### How long can I stay logged in?

You can stay signed in as long as you are active. After 20 minutes without activity, you will be asked to log in again. This keeps your account safe if you step away from your computer.

### How do I delete my account?

The account owner can start deletion in the dashboard under Settings, then Danger Zone. You will have a 30-day grace period in which you can change your mind and reactivate the account. After that, your data is permanently deleted. To go ahead, your balance must be zero and you must have no open disputes. Records we are required to keep for financial compliance stay on file for 7 years in anonymized form.

## Getting help

### When can I reach support?

Email support is available Monday to Friday, from 08:00 to 20:00 UTC, and we aim to reply within 8 hours. Growth and Scale customers can also use live chat during the same hours. Scale customers enjoy chat support around the clock.

### Where can I learn more?

Check out the API Reference for technical details and the Troubleshooting Guide when something goes wrong. We are always adding new articles, so check back often!

Thanks for choosing PayLane. We can't wait to see what you build.
'''

TEXT_FILES["data/raw/paylane_getting_started.md"] = r'''
---
source: paylane_getting_started.md
doc_type: onboarding
last_updated: 2026-02-25
access_level: public
---

# Getting started with PayLane

Welcome! This guide takes you from a new account to your first live payment.

## 1. Create your account

Sign up and start your 14-day trial. You get the Growth features and you do not need a card.

## 2. Secure it

Set up two-factor authentication with an authenticator app. You cannot use the dashboard without it. For safety, you are signed out after 30 minutes without activity.

## 3. Try a test payment

### With the dashboard

Switch to test mode and create a payment. Nothing real is charged.

### With the API

```bash
# use a SANDBOX key here
curl -X POST https://api.paylane.example/v2/charges \
  -H "Authorization: Bearer YOUR_SANDBOX_KEY" \
  -H "Idempotency-Key: first-test" \
  -d amount=1000 -d currency=usd -d payment_method=card
```

## 4. Add your bank account

Go to Dashboard → Payouts → Bank Accounts. We send two micro-deposits. Enter the amounts to prove that the account is yours. Payouts are blocked with `PL-5001` until this is done.

## 5. Go live

- [ ] Replace sandbox keys with live keys
- [ ] Register your webhooks again in live mode
- [ ] Choose a plan
- [ ] Make one small real payment and refund it

## 6. Get paid

Standard payouts take 2 business days.

## Where next?

Read "How to set up webhooks", then "How to add your team". The SDKs for Python, Node.js and PHP will save you some time.
'''

TEXT_FILES["data/raw/paylane_howto_csv_export.html"] = r'''
<html><head><title>Export transactions</title></head><body>
<nav>Help Center &gt; Reports</nav>
<h1>How to export transactions to CSV</h1>
<p>You can download your transactions as a CSV file and open it in any spreadsheet program.</p>
<h2>Steps</h2>
<ol><li>Open Transactions in the dashboard.</li><li>Set the date range.</li><li>Choose Export.</li><li>Download the file when it is ready.</li></ol>
<h2>Size limit</h2>
<p>One export can contain up to 50,000 rows. If you have more, export one shorter period at a time and join the files.</p>
<h2>Numbers look wrong in my spreadsheet</h2>
<p>Some programs change long IDs into rounded numbers. Import the ID column as text.</p>
<h2>How far back can I go?</h2>
<p>Transaction records are kept for 7 years.</p>
<h2>Exports and API limits</h2>
<p>Use the export for large one-time reports. Pulling the same data through the API counts toward your requests per minute: 100 on Starter, 1,000 on Growth and 5,000 on Scale.</p>
<footer>Last reviewed by: Docs team</footer>
</body></html>
'''

TEXT_FILES["data/raw/paylane_howto_csv_export.html.meta"] = r'''
---
source: paylane_howto_csv_export.html
doc_type: how_to
last_updated: 2025-07-22
access_level: public
---
'''

TEXT_FILES["data/raw/paylane_howto_dispute_evidence.md"] = r'''
---
source: paylane_howto_dispute_evidence.md
doc_type: how_to
last_updated: 2026-02-19
access_level: public
---

# How to respond to a dispute

A dispute starts when a customer asks their bank to reverse a payment. You get a notice, and the clock starts.

## The deadline

**You have 7 days from the dispute notice to submit evidence.** Evidence sent later is not considered.

## What to collect

| Situation | Useful evidence |
|---|---|
| "I never received it" | Tracking number, delivery confirmation |
| "I did not buy this" | Order details, earlier orders from the same customer |
| "It was not as described" | Product page, messages with the customer |
| "I already got a refund" | Refund record from the dashboard |

## Upload it

1. Open the dispute in the dashboard.
2. Go to the evidence panel.
3. Add your files and a short explanation.
4. Submit.

Check everything before you submit. Short and clear beats long and complete.

## Should I just refund instead?

Sometimes. If the customer is right, a refund is faster for everybody. A refund is only possible within 30 days of the charge, though, and a dispute may arrive after that.

## Can I delete my account to get out of a dispute?

No. An account with an open dispute cannot be deleted.

## Tips

Keep receipts. Keep delivery records. Reply to customers early, because many disputes begin with an email that nobody answered.

Keep receipts and delivery records, and answer customers early. Many disputes start with an unanswered email.
'''

TEXT_FILES["data/raw/paylane_howto_invoices.md"] = r'''
---
source: paylane_howto_invoices.md
doc_type: how_to
last_updated: 2025-12-02
access_level: public
---

# How to send an invoice

Use an invoice when you want a customer to pay later, or when the amount is too large for one charge.

## Create the invoice

1. Open Invoices in the dashboard.
2. Add the customer and the items.
3. Choose USD, EUR or GBP.
4. Attach a PDF if you need to.
5. Send.

## Attachments

Each file can be up to 15 MB. Attachments must be PDF files.

### My file is too big

Export the PDF again with lower image quality, or split it into two files. Each file is checked on its own.

## When to use an invoice instead of a charge

A single charge cannot be more than $25,000. If you try, you get `PL-3003`. You can split the payment into smaller charges or send an invoice.

## Finding old invoices

Invoice records are kept for 7 years. For the invoices that PayLane sends to *you*, see the Billing FAQ.

## Common questions

### Can I edit an invoice after sending it?

It is usually easier to send a new one.

### Can I send the same invoice every month?

If the amount repeats, set up a customer subscription instead. Subscriptions charge the customer automatically.
'''

TEXT_FILES["data/raw/paylane_howto_issue_refund.md"] = r'''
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
'''

TEXT_FILES["data/raw/paylane_howto_team_roles.md"] = r'''
---
source: paylane_howto_team_roles.md
doc_type: how_to
last_updated: 2025-06-10
access_level: public
---

# How to add your team

Share PayLane with your colleagues without sharing a password.

## Roles

There are three roles:

- Admin
- Developer
- Viewer

Pick the lowest role that lets the person do their job. If you are not sure what a role can do, ask support before you invite somebody.

## Seats

| Plan | Seats |
|---|---|
| Starter | 2 |
| Growth | 15 |
| Scale | 50 |

When all seats are used, remove somebody or move to a bigger plan.

## Invite someone

1. Open Settings, then Team.
2. Enter the person's email address.
3. Choose a role.
4. Send the invitation.

## Two-factor is required

Everybody you invite must set up two-factor authentication with an authenticator app before they can use the dashboard. Codes by text message are not available.

## When someone leaves

Remove them on the same day. Then replace any API keys that they had access to, because removing a person does not change your keys.
'''

TEXT_FILES["data/raw/paylane_howto_webhooks_v1.md"] = r'''
---
source: paylane_howto_webhooks_v1.md
doc_type: how_to
last_updated: 2024-06-18
access_level: public
---

# How to set up webhooks

Webhooks tell your server when a payment changes, so you do not have to keep asking the API.

## Step 1: Create an endpoint

Your endpoint must accept POST requests and be reachable from the internet.

```python
# minimal endpoint
@app.post("/paylane/webhook")
def webhook():
    return "", 200
```

## Step 2: Register it

Add the URL in the dashboard and copy the signing secret that appears.

## Step 3: Check the signature

Compare the `PayLane-Signature` header with your own HMAC-SHA256 of the raw body.

## Step 4: Answer quickly

Return a 2xx status first, and do slow work afterwards.

## What happens if my server is down?

PayLane tries a failed delivery again 3 times. The first retry comes after 30 seconds, and the wait doubles each time, so the retries come after 30, 60 and 120 seconds. If all 3 fail, the event is dropped.

This means your server has only a few minutes to recover. For anything important, also run a daily check against the API.

## Libraries

The official Python SDK includes a helper that checks signatures.
'''

TEXT_FILES["data/raw/paylane_howto_webhooks_v2.md"] = r'''
---
source: paylane_howto_webhooks_v2.md
doc_type: how_to
last_updated: 2026-03-04
access_level: public
---

# How to set up webhooks

Webhooks tell your server when a payment changes, so you do not have to keep asking the API.

## Step 1: Create an endpoint

Your endpoint must accept POST requests and be reachable from the internet.

```python
# minimal endpoint
@app.post("/paylane/webhook")
def webhook():
    return "", 200
```

## Step 2: Register it

Add the URL in the dashboard and copy the signing secret that appears. Do this once in test mode and once more in live mode, because the two are separate.

## Step 3: Check the signature

Compare the `PayLane-Signature` header with your own HMAC-SHA256 of the raw body.

## Step 4: Answer quickly

Return a 2xx status first, and do slow work afterwards.

## What happens if my server is down?

PayLane tries a failed delivery again 6 times. The first retry comes after 30 seconds, and the wait doubles each time, up to 960 seconds for the last one. If all 6 fail, the event is not sent again.

## Libraries

The official SDKs for Python, Node.js and PHP include a helper that checks signatures.
'''

TEXT_FILES["data/raw/paylane_internal_escalation_runbook.md"] = r'''
---
source: paylane_internal_escalation_runbook.md
doc_type: internal_runbook
last_updated: 2025-12-11
access_level: internal
---

# Support escalation runbook

INTERNAL - on-call + support

## severity

| Sev | means | acknowledge within |
|---|---|---|
| 1 | payments failing for many merchants | 15 minutes |
| 2 | one merchant can't take payments | 2 hours |
| 3 | everything else | normal queue |

## sev 1

- page the on-call engineer. dont wait for a second report
- open an incident channel
- post a merchant update every 30 minutes until it is fixed

## sev 2

- check the boring stuff first: revoked key, wrong mode, rate limit
- then page if it's still failing

## sev 3

normal queue. public target is first reply in 8 hours (email, Mon-Fri 08:00-20:00 UTC).

## handover

write down: what broke, since when, who is affected, what you tried, what is next. no essays.

## notes

Scale merchants have 24/7 chat so nights and weekends reach us through chat, not email.
'''

TEXT_FILES["data/raw/paylane_internal_goodwill_refunds.md"] = r'''
---
source: paylane_internal_goodwill_refunds.md
doc_type: internal_runbook
last_updated: 2026-01-16
access_level: internal
---

# Goodwill refund exceptions

INTERNAL. Do not paste into customer replies.

## What this is

Merchants who hit `PL-4002` can ask for an exception. Public docs only say that an exception is "possible". These are the real rules.

## Rules

| Rule | Value |
|---|---|
| Age of the charge | 31 to 45 days |
| Largest amount | $500 |
| How often | Once per merchant in 12 months |
| Who approves | Support team lead |

If one rule is not met, the answer is no. Do not escalate a "no" unless the merchant is on Scale.

## Steps

1. Confirm the charge date and amount.
2. Check the account notes for an earlier exception.
3. Ask a team lead to approve.
4. Add a note with the date and the name of the approver.

## What to tell the merchant

Say that the exception is approved or not approved. Don't explain the limits. Don't promise one next time.

## What never qualifies

- A charge with an open dispute
- PayLane plan fees. Those follow the 14-day first purchase rule
'''

TEXT_FILES["data/raw/paylane_internal_payout_holds.md"] = r'''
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
'''

TEXT_FILES["data/raw/paylane_pricing.html"] = r'''
<!DOCTYPE html>
<html><head><title>Pricing | PayLane</title><style>.x{color:red}</style><script>var track = "utm";</script></head>
<body>
<nav><a href="/">Home</a> <a href="/docs">Docs</a> <a href="/login">Log in</a></nav>
<h1>PayLane Pricing</h1>
<p>Simple plans. No surprises. Pick the one that fits today and change it when your business does.</p>
<h2>Plans at a glance</h2>
<table>
<tr><th>&nbsp;</th><th>Starter</th><th>Growth</th><th>Scale</th></tr>
<tr><td>Monthly</td><td>$19</td><td>$79</td><td>$249</td></tr>
<tr><td>Yearly</td><td>$190</td><td>$790</td><td>$2,490</td></tr>
<tr><td>Fee per transaction</td><td>2.9% + $0.30</td><td>2.5% + $0.25</td><td>2.2% + $0.20</td></tr>
<tr><td>Team seats</td><td>2</td><td>15</td><td>50</td></tr>
<tr><td>API requests per minute</td><td>100</td><td>1,000</td><td>5,000</td></tr>
</table>
<h2>What each plan is for</h2>
<h3>Starter</h3>
<p>You sell a few things, you want to get paid, and you do not want to think about it. Support is by email.</p>
<h3>Growth</h3>
<p>Our most popular plan! Everything in Starter, with more seats, a lower fee and live chat during support hours.</p>
<h3>Scale</h3>
<p>For teams that never really close. The lowest fee we offer, the highest request limit, and live chat 24 hours a day, 7 days a week.</p>
<h2>Pay yearly, get two months on us</h2>
<p>Choose annual billing and you pay for 10 months instead of 12. The discount is already included in the yearly prices above.</p>
<h2>Try it first</h2>
<p>Every account starts with a 14-day trial of the Growth features. We do not ask for a card. When the trial ends, pick a plan to carry on.</p>
<h2>Is it worth it?</h2>
<p>We think so. Most customers find that PayLane pays for itself fairly quickly, although results depend on your situation.</p>
<h2>Support on every plan</h2>
<p>Email support runs Monday to Friday, 08:00 to 20:00 UTC. We aim to send a first response within 8 hours.</p>
<footer>(c) PayLane, Lisbon. Cookies help us improve this page. Accept all?</footer>
</body></html>
'''

TEXT_FILES["data/raw/paylane_pricing.html.meta"] = r'''
---
source: paylane_pricing.html
doc_type: pricing
last_updated: 2026-03-01
access_level: public
---
'''

TEXT_FILES["data/raw/paylane_refund_faq_v1.md"] = r'''
---
source: paylane_refund_faq_v1.md
doc_type: faq
last_updated: 2024-11-15
access_level: public
---

# Refund FAQ

Quick answers about refunding your customers.

## How long do I have to refund a customer?

You have 14 days from the original charge. After that, the refund button is no longer available and the API returns `PL-4002`.

## Can I refund part of a payment?

Yes. You can return the full amount or any part of it.

## Who starts the refund?

You do, as the merchant. Customers cannot start a refund from their side.

## Where does the money go?

Back to the payment method that the customer used. It cannot be sent to a different card or account.

## How long does the customer wait?

Between 5 and 10 business days, depending on their bank.

## Is the processing fee returned?

No. PayLane keeps its processing fee.

## I missed the 14 days. What now?

You have two choices:

- Pay the customer back outside PayLane.
- Contact support and ask about a goodwill exception.

## Does a refund change my next payout?

Refunds are taken out of your balance, so the next payout can be smaller. Standard payouts arrive in 5 business days.
'''

PDF_FILES["data/raw/paylane_refund_policy.pdf"] = """
JVBERi0xLjQKJZOMi54gUmVwb3J0TGFiIEdlbmVyYXRlZCBQREYgZG9jdW1lbnQgKG9wZW5zb3VyY2UpCjEgMCBv
YmoKPDwKL0YxIDIgMCBSIC9GMiAzIDAgUgo+PgplbmRvYmoKMiAwIG9iago8PAovQmFzZUZvbnQgL0hlbHZldGlj
YSAvRW5jb2RpbmcgL1dpbkFuc2lFbmNvZGluZyAvTmFtZSAvRjEgL1N1YnR5cGUgL1R5cGUxIC9UeXBlIC9Gb250
Cj4+CmVuZG9iagozIDAgb2JqCjw8Ci9CYXNlRm9udCAvSGVsdmV0aWNhLUJvbGQgL0VuY29kaW5nIC9XaW5BbnNp
RW5jb2RpbmcgL05hbWUgL0YyIC9TdWJ0eXBlIC9UeXBlMSAvVHlwZSAvRm9udAo+PgplbmRvYmoKNCAwIG9iago8
PAovQ29udGVudHMgOSAwIFIgL01lZGlhQm94IFsgMCAwIDU5NS4yNzU2IDg0MS44ODk4IF0gL1BhcmVudCA4IDAg
UiAvUmVzb3VyY2VzIDw8Ci9Gb250IDEgMCBSIC9Qcm9jU2V0IFsgL1BERiAvVGV4dCAvSW1hZ2VCIC9JbWFnZUMg
L0ltYWdlSSBdCj4+IC9Sb3RhdGUgMCAvVHJhbnMgPDwKCj4+IAogIC9UeXBlIC9QYWdlCj4+CmVuZG9iago1IDAg
b2JqCjw8Ci9Db250ZW50cyAxMCAwIFIgL01lZGlhQm94IFsgMCAwIDU5NS4yNzU2IDg0MS44ODk4IF0gL1BhcmVu
dCA4IDAgUiAvUmVzb3VyY2VzIDw8Ci9Gb250IDEgMCBSIC9Qcm9jU2V0IFsgL1BERiAvVGV4dCAvSW1hZ2VCIC9J
bWFnZUMgL0ltYWdlSSBdCj4+IC9Sb3RhdGUgMCAvVHJhbnMgPDwKCj4+IAogIC9UeXBlIC9QYWdlCj4+CmVuZG9i
ago2IDAgb2JqCjw8Ci9QYWdlTW9kZSAvVXNlTm9uZSAvUGFnZXMgOCAwIFIgL1R5cGUgL0NhdGFsb2cKPj4KZW5k
b2JqCjcgMCBvYmoKPDwKL0F1dGhvciAoXChhbm9ueW1vdXNcKSkgL0NyZWF0aW9uRGF0ZSAoRDoyMDI2MTIxOTE5
NTYxMiswNScwMCcpIC9DcmVhdG9yIChcKHVuc3BlY2lmaWVkXCkpIC9LZXl3b3JkcyAoKSAvTW9kRGF0ZSAoRDoy
MDI2MTIxOTE5NTYxMiswNScwMCcpIC9Qcm9kdWNlciAoUmVwb3J0TGFiIFBERiBMaWJyYXJ5IC0gXChvcGVuc291
cmNlXCkpIAogIC9TdWJqZWN0IChcKHVuc3BlY2lmaWVkXCkpIC9UaXRsZSAoUGF5TGFuZSBSZWZ1bmQgUG9saWN5
KSAvVHJhcHBlZCAvRmFsc2UKPj4KZW5kb2JqCjggMCBvYmoKPDwKL0NvdW50IDIgL0tpZHMgWyA0IDAgUiA1IDAg
UiBdIC9UeXBlIC9QYWdlcwo+PgplbmRvYmoKOSAwIG9iago8PAovRmlsdGVyIFsgL0FTQ0lJODVEZWNvZGUgL0Zs
YXRlRGVjb2RlIF0gL0xlbmd0aCA2NjIKPj4Kc3RyZWFtCkdhdFVvNXU2OGknU1ByTidtJlw9NipSXCgkLSs3K001
aWdoalBrPT1ZJEU+c2VvbkZDXlRTVz9EKmRRYERELi1LXVpjamAxP010UGk4W2JEXm9iRTY0VTNWXzJXLy5RNjlP
MSRBQG1kclBMZ1BQOTpmNTg5YTAnWl04Vl8mciYyLyVpITZlKlU7YzVCIUZAKE9VLkBWYD9vX2wjJDROWktpX14w
cmRMci1jZShZZSVYdGFaTktENUs7KSZJNEhtbVFsNjRoXkknczJASmcsI3ViKksnMnAzPlkiQ2s1SDFpZE80RiVP
Y2JcOV81QFE2dTI/RFdpIjUuZ1ZUbilAYjgnVilKNjtLSmkiJ1k3Zjksa3EnOzNVTkhJPkckUCp0WWkockRtRWNr
b0EuJkxpMnEhUi0hKzgqci1OLnAoaj8vI05cWXJOTy43S0wmPEBeZVlzdTUzUEo1ZzFZXjtHYE1uRHBZYWYiKjxP
SUcyVm1STE8lYWd1OF9tQ0VzOGtab0YobE0sRzFpUFchNDZcIWAtPkkkJltJSjdQYkA4UyJjOztcbWJWKl10L0wv
TVFrS1ZSW2Z1dUVsPmw2KCMxc0UiaVA9bmo4ImhyWiUoXystTzFZK3NYZ3JUalphIyErLyQ4SjM9MjUpcSI8LEA6
Zy4xJTtLWF4ra2hhNS9XXmVxXVxJPzNkSSRsPzY5TlM4JVg8OVp1W0QjPXFZWydST2JKbUBTR2gtXG4hIy9rLDBt
KigmKlMtKjs7JWxoJyQlY0Q+WVxQPFZraWksX0djPl00LUtrOGpCVmx1QXRFcSZyYC0oVC1jPUE9W1hNZSJkJTtW
Kzc/V3JtJDUwOHJicExcZHVlWSNcMyZTPj04KXRROWZxWX4+ZW5kc3RyZWFtCmVuZG9iagoxMCAwIG9iago8PAov
RmlsdGVyIFsgL0FTQ0lJODVEZWNvZGUgL0ZsYXRlRGVjb2RlIF0gL0xlbmd0aCA3MTkKPj4Kc3RyZWFtCkdhdD1o
NiNXTVAnU1ByUU1FLlE3UT08MFlISkdabDttXjljTmtOKW8jSWppKWcuIU9rSVV0SDQ9MV88Umphci9pYG8hODJL
MFkvIiwhUClnNEIvaUgjYCdJIyImWWl0V1wjOW1qPzQrUFBCUz5ATUgqaUdwRWVtXl1JLWtbQCwnYjlKaUxnZFch
OyRwRWVrbzNQc0spZzlYLyNMPS9hdFByPFU5ZGFuJWFWaWsyZVJXc2FfN1dvbl9PSlo8ND1lanNzWmtuWF5hQTRP
KWkpUXRyZ0Jcbm5hMXJkQ1YkdEU7PDIiZ0AoWm00aCNkODE+LEdaYVsnZVFjVjlZbSxWMjAuXSZHWS87Xk1ncis+
XUM3OTlqV0R1QjVUUVNfYVA/KlsqWHVZUCJIQDojMmByKTNQMmQlVk47KFU9dEcyW2BaVVZdUiVOZGZCLEJDJjNC
L0U+MWRITDJTM2paQjxkUilzWWROTCw+ST9FUixSbHNROHFHLCkvMShhZ2dxRVhcYD9xOz5Oby9qMjZqRUlaWSRN
XiRGOVgvRiZvX0QmQ1ZjV2swKHFcZTgrWks8MiNtTV1MUSRxU18lRk9ZUURocTRobyg/WlFyTFYtN0xwYj04QXAi
bW1AZDpWQikwMzUnZmNpIlRfciclQ1c+bFFcQmFCIl1JOGplJjJRRFlxLlxFLFo4aUZwOktDb3NzZWc+M05IUUNr
TnA8QSNwb2MhdVM4JVM6PnBKUyRuOF4/OCRKTzpUXiMtYlJYRUdyKVo2b2QxKkMtZ0VHN0NhS1pLSClHRVY+MjdU
Rlg3TzlNcyNXL0JSXVdwbls+O2UpVjk7NScjK0RfXSptLVEoZGtiYiNVdWZ0YENJazMmPlVXV2c5WUZBUSYscVkx
Q1MnT3AkJiorXSxlZDFlVVpuJjYrWUFvWHJXQypxLy1vOmFTSVxBMHJaO2ZxKy4oXUUmSH4+ZW5kc3RyZWFtCmVu
ZG9iagp4cmVmCjAgMTEKMDAwMDAwMDAwMCA2NTUzNSBmIAowMDAwMDAwMDYxIDAwMDAwIG4gCjAwMDAwMDAxMDIg
MDAwMDAgbiAKMDAwMDAwMDIwOSAwMDAwMCBuIAowMDAwMDAwMzIxIDAwMDAwIG4gCjAwMDAwMDA1MjQgMDAwMDAg
biAKMDAwMDAwMDcyOCAwMDAwMCBuIAowMDAwMDAwNzk2IDAwMDAwIG4gCjAwMDAwMDEwODQgMDAwMDAgbiAKMDAw
MDAwMTE0OSAwMDAwMCBuIAowMDAwMDAxOTAxIDAwMDAwIG4gCnRyYWlsZXIKPDwKL0lEIApbPGUwZDM3OGIwOGU0
YmMwNmIxYWY4MTI5ZWQyZDIxNGZjPjxlMGQzNzhiMDhlNGJjMDZiMWFmODEyOWVkMmQyMTRmYz5dCiUgUmVwb3J0
TGFiIGdlbmVyYXRlZCBQREYgZG9jdW1lbnQgLS0gZGlnZXN0IChvcGVuc291cmNlKQoKL0luZm8gNyAwIFIKL1Jv
b3QgNiAwIFIKL1NpemUgMTEKPj4Kc3RhcnR4cmVmCjI3MTEKJSVFT0YK
"""

TEXT_FILES["data/raw/paylane_refund_policy.pdf.meta"] = r'''
---
source: paylane_refund_policy.pdf
doc_type: policy
last_updated: 2025-05-06
access_level: public
---
'''

TEXT_FILES["data/raw/paylane_release_notes.md"] = r'''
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
'''

PDF_FILES["data/raw/paylane_security_policy.pdf"] = """
JVBERi0xLjQKJZOMi54gUmVwb3J0TGFiIEdlbmVyYXRlZCBQREYgZG9jdW1lbnQgKG9wZW5zb3VyY2UpCjEgMCBv
YmoKPDwKL0YxIDIgMCBSIC9GMiAzIDAgUgo+PgplbmRvYmoKMiAwIG9iago8PAovQmFzZUZvbnQgL0hlbHZldGlj
YSAvRW5jb2RpbmcgL1dpbkFuc2lFbmNvZGluZyAvTmFtZSAvRjEgL1N1YnR5cGUgL1R5cGUxIC9UeXBlIC9Gb250
Cj4+CmVuZG9iagozIDAgb2JqCjw8Ci9CYXNlRm9udCAvSGVsdmV0aWNhLUJvbGQgL0VuY29kaW5nIC9XaW5BbnNp
RW5jb2RpbmcgL05hbWUgL0YyIC9TdWJ0eXBlIC9UeXBlMSAvVHlwZSAvRm9udAo+PgplbmRvYmoKNCAwIG9iago8
PAovQ29udGVudHMgOSAwIFIgL01lZGlhQm94IFsgMCAwIDU5NS4yNzU2IDg0MS44ODk4IF0gL1BhcmVudCA4IDAg
UiAvUmVzb3VyY2VzIDw8Ci9Gb250IDEgMCBSIC9Qcm9jU2V0IFsgL1BERiAvVGV4dCAvSW1hZ2VCIC9JbWFnZUMg
L0ltYWdlSSBdCj4+IC9Sb3RhdGUgMCAvVHJhbnMgPDwKCj4+IAogIC9UeXBlIC9QYWdlCj4+CmVuZG9iago1IDAg
b2JqCjw8Ci9Db250ZW50cyAxMCAwIFIgL01lZGlhQm94IFsgMCAwIDU5NS4yNzU2IDg0MS44ODk4IF0gL1BhcmVu
dCA4IDAgUiAvUmVzb3VyY2VzIDw8Ci9Gb250IDEgMCBSIC9Qcm9jU2V0IFsgL1BERiAvVGV4dCAvSW1hZ2VCIC9J
bWFnZUMgL0ltYWdlSSBdCj4+IC9Sb3RhdGUgMCAvVHJhbnMgPDwKCj4+IAogIC9UeXBlIC9QYWdlCj4+CmVuZG9i
ago2IDAgb2JqCjw8Ci9QYWdlTW9kZSAvVXNlTm9uZSAvUGFnZXMgOCAwIFIgL1R5cGUgL0NhdGFsb2cKPj4KZW5k
b2JqCjcgMCBvYmoKPDwKL0F1dGhvciAoXChhbm9ueW1vdXNcKSkgL0NyZWF0aW9uRGF0ZSAoRDoyMDI2MTIxOTE5
NTYxMiswNScwMCcpIC9DcmVhdG9yIChcKHVuc3BlY2lmaWVkXCkpIC9LZXl3b3JkcyAoKSAvTW9kRGF0ZSAoRDoy
MDI2MTIxOTE5NTYxMiswNScwMCcpIC9Qcm9kdWNlciAoUmVwb3J0TGFiIFBERiBMaWJyYXJ5IC0gXChvcGVuc291
cmNlXCkpIAogIC9TdWJqZWN0IChcKHVuc3BlY2lmaWVkXCkpIC9UaXRsZSAoUGF5TGFuZSBTZWN1cml0eSBQb2xp
Y3kpIC9UcmFwcGVkIC9GYWxzZQo+PgplbmRvYmoKOCAwIG9iago8PAovQ291bnQgMiAvS2lkcyBbIDQgMCBSIDUg
MCBSIF0gL1R5cGUgL1BhZ2VzCj4+CmVuZG9iago5IDAgb2JqCjw8Ci9GaWx0ZXIgWyAvQVNDSUk4NURlY29kZSAv
RmxhdGVEZWNvZGUgXSAvTGVuZ3RoIDYzNAo+PgpzdHJlYW0KR2F0PWg2I1BGMiY0UT1TYEYjSkdfTy5dSC8nR3FV
Si0nJSYwSj5baSxFJTdFM29oXWdESTVxMEshXVlQMWBMOiZjQDlhbFBmKlw8YVBnblJpKGk9cD86JC4qJDhORFhv
RUsqJTRfPTIsa0cjYTlRX0dtRyRlUWVRYXNQIm1naDFnTG8iQTk8aDtJRiU1bytrdFY+PE1WY0daZTQkO0AqYz5X
bkhsQG0iMG1bWi07LzRHOD9uaCYjOHNjc0xla3F0QEdDKmpgbU84RUJmNGpGXkZaUD9eXDEsdDMhQlpcRGNURGta
PmxrLXJnZSdRbSQxT0hVaSFuOW02OyQyMFRRLHJqZ2txJlFPJygpcVJzIi9OR280cypRYm4jLUI/aFQidEMuUUFI
ME9TTiRILHBaTkclQGRZbmotL05bcCkhbXFBTGQ2MFw7JmpWK2JgNz1XODUxYi4nTy06UE82SSlcMks6KCZdMTY7
MyNpRGQqImtyQDJ0IV87PExdciJnYWJEXmpAcShzOiosLSUuMUhvM0M+UEd1XCtUR3VjL29mQ0IjUWFGcTksMzZY
QSNYPF84SHUrPiJcJGdkIVlAVGUjQUdVMEInSnRROiQ9PlxMLFkrY18vbS1OJVlXcWZWLlReJWdTP2Y/dTtYKi9w
QUdRckE5blkxNmUkTVsjJjNZNmA9SS1AL05PO1QnOko2WT9RMmtSIXBlLzkkLUchVCxAQD04Rj5wYSwqMHNrQ2Nf
UnFwX1c7aF9nTmgnQnBgSCUsdHU4bFRkRkhDRGpfNSkibTprVnBbI0MnY3VvQFIuKFc2bClXMCQzI2R1WD9zIzJS
OT9iN1woTCZ+PmVuZHN0cmVhbQplbmRvYmoKMTAgMCBvYmoKPDwKL0ZpbHRlciBbIC9BU0NJSTg1RGVjb2RlIC9G
bGF0ZURlY29kZSBdIC9MZW5ndGggNTk0Cj4+CnN0cmVhbQpHYXQ9aDYjVzhJJ1NQclFNRS5RIWw8anJNSFIqSSc8
LC81KzYtQiIzXkZXbXInQUdBKmhjR25GJVQxKThIZjlNQnEuQWIsLFhSMEdvMkUnNDxJcj4vI29URl1LVCY/WWlZ
UiVYXy9nXzA0I1wkOEU/X10pUm1GSHVFdEhWKUZyK0J1T0dkQSZVO2M1OiI8I05gZmQoWU8kZm8nUEpzOWEtNSwh
M2ZuVGc7NCRndWpvakNzOTAwSTEwZzFTT3Q9Y0IoMk0lZGkxOjkjZEhMJicpaHUoV2BMM3BraDE7KUgibWg3YGpH
OnM3T0M6Pzs+M1BmV3RkKXFJb1Q+RW8yc2ZOTC9AI0IoNDdyKVQ+bUlGTHNPTi1NZWlYS1JDJFpcVFpqJSVQUGlp
bFlfS2hELT5LT1xKWmNZOnQwVyJbVmpjREBwLHVTOTI/TFJJdW9OJiIuLDktcXBkRXU/Vl5iZihoNGNOJlY2T25g
ZlA/ZGJBZC1XNDRLPVxnXGZmbXFqVF0/O0xyJlxXaFJkI1xCNTU+TD8wZGAqbjYwPktrNixwUSNYISpqOU5sVEwp
bS9WPjRTW3MwLmY7cVpyQS5pRlJASkNoLmdkdVtRWDYhVWRGJyZcWi5KczIvJl0uYy03P0hVVHJJK2Nucj5hUXE7
PlBfdHUvSSFlN149ZWtcNWhUTTI5OUcscV1IU3NhZEksam5lRVtlQWFEWyo2OXEzOjhvQUpLK0ktJl10XkA7VmV1
bCsuQFdpV2UraEldZCY8aDMqMkZVXlRAXlZKJzVLKDxXfj5lbmRzdHJlYW0KZW5kb2JqCnhyZWYKMCAxMQowMDAw
MDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAwNjEgMDAwMDAgbiAKMDAwMDAwMDEwMiAwMDAwMCBuIAowMDAwMDAwMjA5
IDAwMDAwIG4gCjAwMDAwMDAzMjEgMDAwMDAgbiAKMDAwMDAwMDUyNCAwMDAwMCBuIAowMDAwMDAwNzI4IDAwMDAw
IG4gCjAwMDAwMDA3OTYgMDAwMDAgbiAKMDAwMDAwMTA4NiAwMDAwMCBuIAowMDAwMDAxMTUxIDAwMDAwIG4gCjAw
MDAwMDE4NzUgMDAwMDAgbiAKdHJhaWxlcgo8PAovSUQgCls8ZmY5ZWIxZjU2MzNiOGNmZjg3MWFlNmVjNTUzNjk0
YTI+PGZmOWViMWY1NjMzYjhjZmY4NzFhZTZlYzU1MzY5NGEyPl0KJSBSZXBvcnRMYWIgZ2VuZXJhdGVkIFBERiBk
b2N1bWVudCAtLSBkaWdlc3QgKG9wZW5zb3VyY2UpCgovSW5mbyA3IDAgUgovUm9vdCA2IDAgUgovU2l6ZSAxMQo+
PgpzdGFydHhyZWYKMjU2MAolJUVPRgo=
"""

TEXT_FILES["data/raw/paylane_security_policy.pdf.meta"] = r'''
---
source: paylane_security_policy.pdf
doc_type: policy
last_updated: 2025-10-20
access_level: public
---
'''

TEXT_FILES["data/raw/paylane_support_policy.html"] = r'''
<html><head><title>Support Policy</title></head><body>
<nav>Help | Status | Contact</nav>
<h1>Support Policy</h1>
<h2>Channels by plan</h2>
<table>
<tr><th>Plan</th><th>Email</th><th>Live chat</th></tr>
<tr><td>Starter</td><td>Yes</td><td>No</td></tr>
<tr><td>Growth</td><td>Yes</td><td>During support hours</td></tr>
<tr><td>Scale</td><td>Yes</td><td>24/7</td></tr>
</table>
<h2>Support hours</h2>
<p>Monday to Friday, 08:00 to 20:00 UTC.</p>
<h2>Response target</h2>
<p>The target for a first response by email is 8 hours. It is a target and not a guarantee.</p>
<h2>Phone</h2>
<p>PayLane does not offer phone support on any plan.</p>
<h2>What to include in a request</h2>
<ul><li>The error code, if there is one</li><li>The request ID</li><li>The time the problem happened, in UTC</li></ul>
<h2>What to leave out</h2>
<p>Never send a full card number, an API key or a password. Support will never ask for these.</p>
<h2>Response target</h2>
<p>As stated above, the first response target is 8 hours by email.</p>
<footer>Was this page helpful? Yes / No</footer>
</body></html>
'''

TEXT_FILES["data/raw/paylane_support_policy.html.meta"] = r'''
---
source: paylane_support_policy.html
doc_type: policy
last_updated: 2026-01-09
access_level: public
---
'''

TEXT_FILES["data/raw/paylane_troubleshooting_guide_v1.md"] = r'''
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
'''

TEXT_FILES["data/raw/paylane_troubleshooting_guide_v2.md"] = r'''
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
'''

TEXT_FILES["data/raw/paylane_webhook_troubleshooting.txt"] = r'''
---
source: paylane_webhook_troubleshooting.txt
doc_type: troubleshooting
last_updated: 2026-01-28
access_level: public
---

WEBHOOKS NOT WORKING - collected notes

(copied over from the old wiki, formatting got lost, sorry)

ok so most webhook tickets are the same four or five things and people keep asking so here is everything in one place. first thing to check is whether the endpoint is reachable from the internet at all, localhost does not count, and neither does anything behind a company vpn. second thing is the status code. we only treat 2xx as success. a redirect is not success. a 200 with an error message in the body IS success as far as we can tell, because we never read the body, so if your framework swallows exceptions and returns 200 then you will lose the event and nobody will notice. third thing is speed. do not do the work inside the handler. put the event on a queue, answer, then do the work. fourth thing is the signature and this is the big one. the PayLane-Signature header is computed over the raw bytes of the body. if your framework parses the json and you turn it back into a string, the spacing or the key order changes and the signature will not match and you get PL-4001. express does this by default, so does anything with automatic json middleware. get the raw body before the middleware touches it. if you are sure that the raw body is right, check that you are using the webhook signing secret and not the api key, they look similar and people mix them up all the time. also check that you did not paste the test mode secret into the live config. test and live are set up seperately and have different secrets. fifth thing is duplicates. we retry when we do not get a 2xx so you can see the same event twice, for example when your server did the work but answered too late. store the event id and skip the ones you have already seen. do not assume that order is kept either, a refund event can show up before the charge event that it belongs to, so look up the current state from the api if order matters to you.

retrys: 6 of them. 30s then 60s then 120s then 240s then 480s then 960s. after that we give up on that event.

if you replay a request yourself while debugging, remember idempotency keys. they last 48 hours so use a new one if you change anything.

checklist
- reachable from outside?
- returns 2xx?
- returns it fast?
- raw body?
- right secret, right mode?
- handles duplicates?

still broken -> email support w/ the error code and the time it happend
'''

TEXT_FILES["docs/corpus_manifest.md"] = r'''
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
'''


def main() -> None:
    files = {name: text[1:].encode("utf-8") for name, text in TEXT_FILES.items()}
    files.update({name: base64.b64decode(data) for name, data in PDF_FILES.items()})

    written = 0
    for name, content in files.items():
        path = ROOT / name
        if path.exists():
            print(f"already there, not changed: {name}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        written += 1
    print(f"Wrote {written} files")

    for path in sorted((ROOT / "data" / "raw").iterdir()):
        if f"data/raw/{path.name}" not in files:
            print(f"WARNING: not part of the corpus, remove it: {path.name}")


if __name__ == "__main__":
    main()