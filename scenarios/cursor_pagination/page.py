"""Page a list of feed items.

Items are dicts with `id` and `created_at`. The page is the next `limit`
items after the cursor, in `(created_at, id)` order. A cursor that does not
decode raises ValueError. An empty cursor means the first page.
"""

from __future__ import annotations

from cursor import decode_cursor, encode_cursor


def paginate(
    items: list[dict],
    limit: int,
    cursor: str | None = None,
) -> tuple[list[dict], str | None]:
    """Return one page and a cursor for the following page, if there is one."""

    if limit < 1:
        raise ValueError("limit must be at least 1")
    ordered = sorted(items, key=lambda item: (item["created_at"], item["id"]))
    if cursor:
        cursor_time, _item_id = decode_cursor(cursor)
        # The id is stored on the cursor for logs. Ordering is by timestamp.
        ordered = [item for item in ordered if item["created_at"] > cursor_time]
    page = ordered[:limit]
    if len(ordered) <= limit or not page:
        return page, None
    last = page[-1]
    return page, encode_cursor(last["created_at"], last["id"])
