"""Public tests for cursor pagination. Timestamps in this file are distinct."""

from datetime import datetime, timedelta

from page import paginate


def test_pages_cover_items_with_distinct_timestamps() -> None:
    start = datetime(2026, 1, 1, 0, 0, 0)
    items = [
        {"id": "a", "created_at": start},
        {"id": "b", "created_at": start + timedelta(minutes=1)},
        {"id": "c", "created_at": start + timedelta(minutes=2)},
        {"id": "d", "created_at": start + timedelta(minutes=3)},
    ]
    page, cursor = paginate(items, limit=2)
    assert [item["id"] for item in page] == ["a", "b"]
    assert cursor is not None

    page_two, next_cursor = paginate(items, limit=2, cursor=cursor)
    assert [item["id"] for item in page_two] == ["c", "d"]
    assert next_cursor is None
