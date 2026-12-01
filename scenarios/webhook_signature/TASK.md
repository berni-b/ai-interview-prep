# Webhook signature

Partners report two failures. Deliveries they signed are rejected when the JSON body is pretty-printed, even though the signature was computed over those exact bytes. Separately, a delivery from an hour ago is accepted.

`sign` and `verify` live in `signature.py`. The signed payload is `b"<timestamp>." + body`, where `body` is the raw request bytes, not a re-serialized document. A delivery is fresh when `abs(now - timestamp) <= 300` seconds. `verify_request` reads `X-Timestamp` and `X-Signature`. A missing signature or a missing timestamp is rejected. Digests are hex SHA-256.

## Run the public tests

From the repo root:

```bash
python scripts/check.py webhook_signature
```

Time box: 45 minutes.
