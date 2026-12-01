"""Public tests for webhook signatures. The body is already canonical JSON."""

from signature import sign, verify


def test_round_trip_compact_json() -> None:
    body = b'{"a":1,"b":2}'
    secret = b"topsecret"
    now = 1_700_000_000
    signature = sign(body, secret, now)
    assert verify(body, secret, now, signature, now) is True
