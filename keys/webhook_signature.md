# webhook_signature

Difficulty: interview. Time box: 45 minutes.

## Intended behavior

`sign` HMACs `b"<timestamp>." + body` with SHA-256 and returns hex. `verify` checks that digest against the same raw bytes and rejects a skew greater than 300 seconds in either direction. `verify_request` returns False when `X-Signature` or `X-Timestamp` is absent. Comparison may stay as `==`; constant-time compare is not the ticket.

## The trap

`verify` hashes `_canonical(body)` rather than `body`, so pretty-printed JSON does not match a signature over the raw bytes. Compact sorted JSON happens to survive the round trip, which is why the public test is green. Stale timestamps are accepted: the skew check returns False only when the timestamp is in the future. A missing `X-Timestamp` is replaced with `now`, and the comment calls that an older gateway. The digest compare is `==`. The sealed tests do not cover timing; they fail on the raw body, the stale timestamp, and the missing header.

## Hint ladder

1. If the partner signed the bytes on the wire, what has to be hashed on the way in for a pretty-printed body to verify? And should a timestamp an hour in the past be fresh?
2. Open `scenarios/webhook_signature/signature.py`. Compare the bytes `sign` uses with the bytes `verify` uses, then read the skew branch and the missing-header branch.
3. Verify re-serializes JSON, ignores skew unless the clock is ahead, and invents a timestamp when the header is absent.
4. Hash `body` unchanged inside `verify`. Reject when `abs(now - timestamp)` is greater than `TOLERANCE_SECONDS`. In `verify_request`, return False when `X-Timestamp` is missing instead of substituting `now`.

## Debrief notes

A strong session signs a pretty-printed body in a scratch call and reads the two payload constructions side by side before editing. Call out a session that only switched to `hmac.compare_digest`, or that fixed whitespace by documenting "send compact JSON" and left the stale-timestamp hole.

## Starter-code expectation

Public tests pass. Sealed tests fail.
