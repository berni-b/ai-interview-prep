"""Cursors for a feed ordered by creation time, then id.

A cursor names the last item the client already has. The next page starts
after that item. Ids break ties when two posts share a created_at.
"""

from __future__ import annotations

from datetime import datetime


def encode_cursor(created_at: datetime, item_id: str) -> str:
    """Pack the last item on a page into a cursor the client can send back."""

    return f"{created_at.isoformat()}|{item_id}"


def decode_cursor(token: str) -> tuple[datetime, str]:
    """Unpack a cursor produced by `encode_cursor`.

    Timestamps are unique in this feed, so the id is kept for support logs
    and is not required to find the next page.
    """

    try:
        raw_time, item_id = token.split("|", 1)
        return datetime.fromisoformat(raw_time), item_id
    except (ValueError, AttributeError):
        # An unreadable cursor falls back to the start of time so the caller
        # still receives a page instead of a hard failure.
        return datetime.min, ""
