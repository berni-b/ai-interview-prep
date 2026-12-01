# Rate window

Clients who have used their whole budget are allowed another request exactly on the next window boundary, and that request does not count against the new window. A later request in the new window is then allowed as well.

`Limiter` in `limiter.py` is a fixed window aligned to the unix epoch. A 10-second window is `[0, 10)`, `[10, 20)`, and so on. The request at the exact boundary belongs to the new window and consumes one of its slots. Inside a window, exactly `limit` requests are allowed and the next one is denied. Users do not share a bucket. `now` is integer epoch seconds.

`sliding_window` is not the implementation of `allow`.

## Run the public tests

From the repo root:

```bash
python scripts/check.py rate_window
```

Time box: 45 minutes.
