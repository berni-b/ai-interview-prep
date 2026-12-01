"""Hidden cases for cursor_pagination. The checker prints counts only."""

from datetime import datetime, timedelta

import pytest

from page import paginate


def _unique_items() -> list[dict]:
    start = datetime(2026, 4, 1, 8, 0, 0)
    return [
        {"id": "a", "created_at": start},
        {"id": "b", "created_at": start + timedelta(minutes=1)},
        {"id": "c", "created_at": start + timedelta(minutes=2)},
    ]


def test_tied_timestamps_are_not_skipped() -> None:
    shared = datetime(2026, 3, 1, 12, 0, 0)
    items = [
        {"id": "a", "created_at": shared},
        {"id": "b", "created_at": shared},
        {"id": "c", "created_at": shared + timedelta(seconds=1)},
    ]
    page, cursor = paginate(items, limit=1)
    assert [item["id"] for item in page] == ["a"]
    page_two, _next = paginate(items, limit=1, cursor=cursor)
    assert [item["id"] for item in page_two] == ["b"]


def test_empty_cursor_is_the_first_page() -> None:
    items = _unique_items()
    page, cursor = paginate(items, limit=2, cursor=None)
    assert [item["id"] for item in page] == ["a", "b"]
    assert cursor is not None


def test_last_page_is_short_and_has_no_cursor() -> None:
    items = _unique_items()
    _first, cursor = paginate(items, limit=2)
    page, next_cursor = paginate(items, limit=2, cursor=cursor)
    assert [item["id"] for item in page] == ["c"]
    assert next_cursor is None


def test_malformed_cursor_raises() -> None:
    with pytest.raises(ValueError):
        paginate(_unique_items(), limit=2, cursor="not-a-cursor")
