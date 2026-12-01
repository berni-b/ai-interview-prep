# Idempotency key

Retries after a gateway timeout never produce a payment. The first call raises `ChargeError`. The retry, with the same idempotency key and the same amount, does not call the gateway again.

Expected behavior of `charge` in `charge.py`:

- A successful charge is stored under the key. A replay with the same key and the same amount returns the original receipt and does not call the gateway again.
- If the gateway raises `ChargeError`, the key stays unused. The retry calls the gateway again and, when that call succeeds, returns the new receipt.
- The same key with a different amount raises `ConflictError`.
- An unknown key is a new charge.

Amounts are integer cents. The gateway is a callable `(amount: int) -> dict`.

## Run the public tests

From the repo root:

```bash
python scripts/check.py idempotency_key
```

Time box: 45 minutes.
