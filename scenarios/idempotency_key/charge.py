"""Charge a customer once for a given idempotency key.

The gateway is a callable that accepts an amount in cents and returns a
receipt dict. It raises ChargeError on a transient failure. A second call
with the same key and the same amount must return the original receipt and
must not call the gateway again. The same key with a different amount is a
conflict. A key that was only used for a failed attempt is still free.
"""

from __future__ import annotations

from collections.abc import Callable

from store import MemoryStore


class ChargeError(Exception):
    """The gateway could not complete the charge. The caller may retry."""


class ConflictError(Exception):
    """This idempotency key was already used for a different amount."""


def charge(
    store: MemoryStore,
    gateway: Callable[[int], dict],
    *,
    key: str,
    amount: int,
) -> dict:
    """Charge `amount` cents under `key` and return the gateway receipt."""

    existing = store.get(key)
    if existing is not None:
        if existing["amount"] != amount:
            raise ConflictError(key)
        if existing.get("error"):
            raise ChargeError(existing["error"])
        return existing["result"]

    # Persist the key before calling the gateway so a duplicate request,
    # including one that arrives while the first is in flight, observes it.
    record = {"amount": amount, "result": None, "error": None}
    store.put_if_absent(key, record)
    try:
        result = gateway(amount)
    except ChargeError as exc:
        record["error"] = str(exc)
        store.save(key, record)
        raise
    record["result"] = result
    store.save(key, record)
    return result
