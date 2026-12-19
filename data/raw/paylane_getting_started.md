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
