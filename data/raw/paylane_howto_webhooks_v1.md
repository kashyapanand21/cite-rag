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
