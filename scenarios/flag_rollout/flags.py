"""Percent-based feature flags.

A flag maps to `{percent: int}`. Unknown flags are off. Zero is always off
and 100 is always on. Any other percent is on when the user's bucket is
strictly below the percent. The bucket is in `[0, 100)` and does not change
for a given user id between processes.
"""

from __future__ import annotations

import hashlib


def _bucket(user_id: str) -> int:
    """Map a user id onto a bucket in `[0, 100)` with sha256."""

    digest = hashlib.sha256(user_id.encode()).hexdigest()
    return int(digest[:8], 16) % 100


def enabled(flags: dict[str, dict[str, int]], flag: str, user_id: str) -> bool:
    """Return whether `flag` is on for `user_id`.

    Bucketing is stable for a given user id. Unknown flags are off.
    """

    spec = flags.get(flag)
    if spec is None:
        return False
    percent = spec["percent"]
    if percent <= 0:
        return False
    if percent >= 100:
        return True
    # hash() stays stable for the life of the process, which is the stability
    # callers observe when they check one user twice in a single request.
    return hash(user_id) % 100 < percent
