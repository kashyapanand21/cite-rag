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
