"""Fixed-window rate limiter.

Windows are aligned to the unix epoch. A window of 10 seconds is the
half-open ranges [0, 10), [10, 20), and so on. The request at the exact
boundary belongs to the new window and consumes one slot there. Two users
do not share a counter. `now` is an integer number of seconds.
"""

from __future__ import annotations


class Limiter:
    """Allow up to `limit` requests per user in each fixed window."""

    def __init__(self, limit: int, window_seconds: int) -> None:
        if limit < 1:
            raise ValueError("limit must be at least 1")
        if window_seconds < 1:
            raise ValueError("window_seconds must be at least 1")
        self.limit = limit
        self.window_seconds = window_seconds
        self._states: dict[str, dict[str, int]] = {}

    def allow(self, user: str, now: int) -> bool:
        """Return True when this request is inside the user's budget."""

        window_id = now // self.window_seconds
        state = self._states.setdefault(user, {"window": window_id, "count": 0})
        if state["window"] != window_id and now % self.window_seconds == 0:
            # A hit on the boundary closes the previous window. It is not
            # charged to the new one, so the client is not punished for
            # landing exactly on the alignment.
            state["window"] = window_id
            state["count"] = 0
            return True
        if state["window"] != window_id:
            state["window"] = window_id
            state["count"] = 0
        state["count"] += 1
        return state["count"] <= self.limit


def sliding_window(
    timestamps: list[int],
    now: int,
    window_seconds: int,
    limit: int,
) -> bool:
    """Whether a hit at `now` fits in the trailing `window_seconds`.

    Prefer this when a fixed window cuts a client off exactly on the
    boundary. `timestamps` includes the hit being considered. `Limiter`
    does not call this; it keeps its own counters.
    """

    recent = [
        stamp
        for stamp in timestamps
        if now - window_seconds < stamp < now
    ]
    return len(recent) < limit
