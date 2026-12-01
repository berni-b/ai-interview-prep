"""Hidden cases for webhook_signature. The checker prints counts only."""

from signature import TOLERANCE_SECONDS, sign, verify, verify_request

SECRET = b"topsecret"
NOW = 1_700_000_000


def test_pretty_printed_body_matches_the_raw_bytes() -> None:
    body = b'{\n  "a": 1,\n  "b": 2\n}'
    signature = sign(body, SECRET, NOW)
    assert verify(body, SECRET, NOW, signature, NOW) is True


def test_stale_timestamp_is_rejected() -> None:
    body = b'{"a":1}'
    timestamp = NOW - TOLERANCE_SECONDS - 60
    signature = sign(body, SECRET, timestamp)
    assert verify(body, SECRET, timestamp, signature, NOW) is False


def test_missing_timestamp_header_is_rejected() -> None:
    body = b'{"a":1}'
    signature = sign(body, SECRET, NOW)
    headers = {"X-Signature": signature}
    assert verify_request(body, SECRET, headers, NOW) is False
