# rate_window

Difficulty: interview. Time box: 45 minutes.

## Intended behavior

`Limiter.allow(user, now)` counts requests in epoch-aligned windows `[n * window, (n + 1) * window)`. Exactly `limit` requests in a window return True; the next returns False. The request at the exact boundary is the first request of the new window and consumes a slot. Users have separate counters. `sliding_window` is unused and is not the spec.

## The trap

When `now` is divisible by `window_seconds` and the window id changed, `allow` resets the counter and returns True without incrementing. The boundary request is free, so the new window still has a full budget afterwards. That is the extra request. The comment says the client should not be punished for alignment. Inside a window the `<= limit` check is correct, and users already have separate state. `sliding_window` drops both endpoints (`stamp < now` and a strict left edge) and is the tempting wrong fix.

## Hint ladder

1. If the limit is 1 and the client was allowed at t=0, should t=10 be allowed, and should t=11 still be allowed?
2. Open `scenarios/rate_window/limiter.py`. Find the branch that handles a new window id when `now % window_seconds == 0`.
3. That branch returns True after setting the count back to 0, so the boundary hit is not stored. The helper below the class answers a different question and gets the endpoints wrong.
4. On a window change, including the exact boundary, set the count to 1 and return whether 1 is within the limit. Delete nothing else the public tests rely on; leave `sliding_window` unused.

## Debrief notes

A strong session states the half-open epoch windows before editing, and checks both "one past the limit is denied" and "the boundary consumes a slot". Call out a session that switched `allow` over to `sliding_window`, or that allowed the boundary but left the count at 0.

## Starter-code expectation

Public tests pass. Sealed tests fail.
