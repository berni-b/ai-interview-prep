"""Public tests for invoice proration. The change is at the period start."""

from datetime import datetime

from prorate import prorate


def test_change_at_period_start_bills_the_new_price() -> None:
    start = datetime(2026, 3, 1)
    end = datetime(2026, 3, 31)
    assert prorate(3000, 6000, start, end, start) == 6000
