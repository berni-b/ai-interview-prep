"""Decide whether an instant falls inside a shift window.

Windows are closed on both ends: a scan at `start` and a scan at `end` are
inside the shift. Instants are naive datetimes. The caller has already
converted them to the building's local time.
"""

from __future__ import annotations

from datetime import datetime


def is_within(now: datetime, start: datetime, end: datetime) -> bool:
    """Return True when `now` is inside the closed interval `[start, end]`."""

    if end < start:
        raise ValueError("end is before start")
    return start <= now < end
