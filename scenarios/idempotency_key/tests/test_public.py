"""Public tests for the idempotency ticket. Covers the successful replay."""

from charge import charge
from store import MemoryStore


def test_replay_returns_the_original_receipt() -> None:
    calls = {"n": 0}

    def gateway(amount: int) -> dict:
        calls["n"] += 1
        return {"receipt": "r1", "amount": amount}

    store = MemoryStore()
    first = charge(store, gateway, key="k1", amount=2500)
    second = charge(store, gateway, key="k1", amount=2500)
    assert first == {"receipt": "r1", "amount": 2500}
    assert second == first
    assert calls["n"] == 1
