"""Public tests for the access-window ticket."""

from datetime import datetime

from window import is_within


def test_scan_at_end_is_inside_the_window() -> None:
    start = datetime(2026, 3, 1, 9, 0)
    end = datetime(2026, 3, 1, 17, 0)
    assert is_within(end, start, end) is True
