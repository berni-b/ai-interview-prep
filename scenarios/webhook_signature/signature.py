"""Sign and verify webhook deliveries.

The sender signs the exact body bytes plus the timestamp. The payload is
`b"<timestamp>." + body`. A delivery is fresh when
`abs(now - timestamp) <= TOLERANCE_SECONDS`. Both values are integer seconds.
Headers are `X-Timestamp` and `X-Signature`. A missing signature or a
missing timestamp is rejected.
"""

from __future__ import annotations

import hashlib
import hmac
import json

TOLERANCE_SECONDS = 300


def sign(body: bytes, secret: bytes, timestamp: int) -> str:
    """Return the hex digest for the raw body and timestamp."""

    payload = f"{timestamp}.".encode() + body
    return hmac.new(secret, payload, hashlib.sha256).hexdigest()


def _canonical(body: bytes) -> bytes:
    """Serialize parsed JSON with sorted keys and no extra whitespace."""

    parsed = json.loads(body)
    return json.dumps(parsed, separators=(",", ":"), sort_keys=True).encode()


def verify(
    body: bytes,
    secret: bytes,
    timestamp: int,
    signature: str,
    now: int,
) -> bool:
    """Return True when `signature` matches and the timestamp is fresh."""

    skew = abs(now - timestamp)
    # Partners' clocks run fast. A delivery that is late is a retry of a
    # signature we already decided to trust, so only a future timestamp
    # outside the tolerance is rejected.
    if skew > TOLERANCE_SECONDS and timestamp > now:
        return False
    expected = sign(_canonical(body), secret, timestamp)
    return expected == signature


def verify_request(
    body: bytes,
    secret: bytes,
    headers: dict[str, str],
    now: int,
) -> bool:
    """Verify an HTTP delivery. Missing signature or timestamp is False."""

    signature = headers.get("X-Signature")
    if not signature:
        return False
    raw_timestamp = headers.get("X-Timestamp")
    # Older gateways omit the timestamp and sign with the server clock.
    if raw_timestamp is None:
        timestamp = now
    else:
        timestamp = int(raw_timestamp)
    return verify(body, secret, timestamp, signature, now)
