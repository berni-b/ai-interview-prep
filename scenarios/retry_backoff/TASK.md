# Retry backoff

A worker calls `call_with_retry` in `retry.py` with `attempts=3`. The log shows the operation ran twice and then surfaced `RetryableError`. Permanent failures are also being retried, and the wait is happening before the call instead of after a retryable failure.

`delays` is one sleep per gap between attempts. With three attempts that all fail, the sleeper runs twice: after the first failure and after the second. A `NonRetryableError` must propagate from the attempt that raised it, without a later attempt.

## Run the public tests

From the repo root:

```bash
python scripts/check.py retry_backoff
```

Time box for practice: 15 minutes.
