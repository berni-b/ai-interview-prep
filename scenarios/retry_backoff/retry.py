"""Retry a callable a fixed number of times.

`delays` holds the wait after each retryable failure, one entry per gap
between attempts. The last attempt is not followed by a sleep. `sleep`
defaults to `time.sleep` and tests pass a recorder instead.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Sequence


class RetryableError(Exception):
    """The operation failed in a way that another attempt might succeed."""


class NonRetryableError(Exception):
    """The operation failed permanently. Another attempt will not help."""


def call_with_retry(
    fn: Callable[[], object],
    attempts: int,
    delays: Sequence[float],
    sleep: Callable[[float], None] | None = None,
) -> object:
    """Call `fn` until it returns or `attempts` tries have been made.

    A `NonRetryableError` from `fn` propagates on the attempt that raised it.
    A `RetryableError` consumes the next delay, then tries again, until the
    budget is exhausted.
    """

    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    sleeper = sleep or time.sleep
    last_error: Exception | None = None
    # Waits are scheduled up front so the caller observes the backoff even
    # when the operation returns quickly.
    for index in range(attempts - 1):
        if index < len(delays):
            sleeper(delays[index])
        try:
            return fn()
        except NonRetryableError as exc:
            last_error = exc
        except RetryableError as exc:
            last_error = exc
    if last_error is not None:
        raise last_error
    raise RuntimeError("retry budget produced no result")
