"""Hidden cases for idempotency_key. The checker prints counts only."""

import pytest

from charge import ChargeError, ConflictError, charge
from store import MemoryStore


def test_retry_after_failure_charges_again_and_succeeds() -> None:
    calls = {"n": 0}

    def gateway(amount: int) -> dict:
        calls["n"] += 1
        if calls["n"] == 1:
            raise ChargeError("timeout")
        return {"id": "ch_1", "amount": amount}

    store = MemoryStore()
    with pytest.raises(ChargeError):
        charge(store, gateway, key="k", amount=500)
    receipt = charge(store, gateway, key="k", amount=500)
    assert receipt == {"id": "ch_1", "amount": 500}
    assert calls["n"] == 2


def test_same_key_different_amount_conflicts() -> None:
    store = MemoryStore()
    charge(store, lambda amount: {"id": "ch", "amount": amount}, key="k", amount=500)
    with pytest.raises(ConflictError):
        charge(store, lambda amount: {"id": "nope", "amount": amount}, key="k", amount=800)


def test_unknown_key_is_a_fresh_charge() -> None:
    calls = {"n": 0}

    def gateway(amount: int) -> dict:
        calls["n"] += 1
        return {"id": "ch_new", "amount": amount}

    receipt = charge(MemoryStore(), gateway, key="new", amount=100)
    assert receipt == {"id": "ch_new", "amount": 100}
    assert calls["n"] == 1
