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
