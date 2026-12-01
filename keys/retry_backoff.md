# retry_backoff

Difficulty: easy. Time box: 15 minutes.

## Intended behavior

`call_with_retry` invokes `fn` up to `attempts` times. `RetryableError` spends one delay and tries again. The delay list has one entry per gap, so three failing attempts sleep twice, after the first call and after the second, never before the first call. `NonRetryableError` propagates immediately.

## The trap

The loop is `range(attempts - 1)`, so the last configured attempt never runs. The sleep is also scheduled at the top of the loop, before `fn`, and `NonRetryableError` is stored and retried like a transient error.

## Hint ladder

1. If three attempts are configured and every call raises, how many times should `fn` run, and when should the first sleep happen relative to the first call?
2. Open `scenarios/retry_backoff/retry.py` and read the loop bound and the `except` clauses.
3. The loop stops one attempt early, the wait runs before the call, and a permanent error is swallowed until the short loop finishes.
4. Loop `attempts` times. Sleep only after a `RetryableError`, and only when another attempt remains. Re-raise `NonRetryableError` inside the handler.

## Debrief notes

A strong session names the attempt count before prompting, then makes one change and re-runs the public test. Call out a session that rewrote the function from scratch, or that accepted a patch which still sleeps before the first call.

## Starter-code expectation

Public tests fail. Sealed tests fail.
