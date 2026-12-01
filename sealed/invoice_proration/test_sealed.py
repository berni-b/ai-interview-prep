"""Hidden cases for invoice_proration. The checker prints counts only.

March 2026 is used because March 1 through March 31 is exactly 30 days,
so the day-weighted charges divide evenly and rounding is not in play.
"""

from datetime import datetime

from prorate import prorate

START = datetime(2026, 3, 1)
END = datetime(2026, 3, 31)


def test_change_on_the_last_afternoon_bills_that_day_at_the_new_price() -> None:
    # 29 days at 3000 and 1 day at 6000.
    change_at = datetime(2026, 3, 30, 15, 0)
    assert prorate(3000, 6000, START, END, change_at) == 3100


def test_midday_change_bills_that_calendar_day_at_the_new_price() -> None:
    # March 16 is day index 15. 15 days at each price.
    change_at = datetime(2026, 3, 16, 12, 0)
    assert prorate(3000, 6000, START, END, change_at) == 4500


def test_downgrade_charges_less_than_the_old_price() -> None:
    change_at = datetime(2026, 3, 16, 12, 0)
    charge = prorate(3000, 1500, START, END, change_at)
    assert charge == 2250
    assert charge < 3000


def test_zero_price_plan_bills_only_the_old_days() -> None:
    change_at = datetime(2026, 3, 16, 12, 0)
    assert prorate(3000, 0, START, END, change_at) == 1500
