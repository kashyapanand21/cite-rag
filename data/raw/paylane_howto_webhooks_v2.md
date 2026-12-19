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
