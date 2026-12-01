"""Hidden cases for access_window. The checker prints counts only."""

from datetime import datetime, timedelta

import pytest

from window import is_within


def test_single_instant_window_contains_that_instant() -> None:
    instant = datetime(2026, 3, 1, 9, 0)
    assert is_within(instant, instant, instant) is True


def test_instant_before_start_is_outside() -> None:
    start = datetime(2026, 3, 1, 9, 0)
    end = datetime(2026, 3, 1, 17, 0)
    assert is_within(start - timedelta(seconds=1), start, end) is False


def test_end_before_start_raises() -> None:
    start = datetime(2026, 3, 1, 17, 0)
    end = datetime(2026, 3, 1, 9, 0)
    with pytest.raises(ValueError):
        is_within(start, start, end)
