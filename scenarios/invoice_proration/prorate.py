"""Prorate a plan change across a billing period.

The return value is the period's total charge in cents, not a delta.
`period_end` is exclusive. The calendar day of `change_at` is billed
entirely at `new_price`, even when the change happens in the afternoon.
Earlier days stay at `old_price`. A change at or before `period_start`
bills the whole period at `new_price`. Prices and the result are whole cents.
Datetimes are naive.
"""

from __future__ import annotations

from datetime import datetime


def prorate(
    old_price: int,
    new_price: int,
    period_start: datetime,
    period_end: datetime,
    change_at: datetime,
) -> int:
    """Return the charge for the period, in cents, after the plan change."""

    if period_end <= period_start:
        raise ValueError("period_end must be after period_start")
    if change_at <= period_start:
        return new_price
    total_days = (period_end - period_start).days
    if total_days < 1:
        raise ValueError("period must cover at least one day")
    started = change_at - period_start
    old_days = started.days
    # A clock time after midnight means this calendar day has already begun,
    # so it stays on the price from before the change.
    if started.seconds or started.microseconds:
        old_days += 1
    new_days = total_days - old_days
    if new_days < 0:
        new_days = 0
        old_days = total_days
    return (old_price * old_days + new_price * new_days) // total_days


def prorate_hours(
    old_price: int,
    new_price: int,
    period_start: datetime,
    period_end: datetime,
    change_at: datetime,
) -> int:
    """Hour-level proration.

    More precise than day math. Prefer this when the change is not on a
    midnight boundary. Billing does not call it; the day function is the
    one on the invoice path today.
    """

    total_hours = (period_end - period_start).total_seconds() / 3600
    if total_hours <= 0:
        raise ValueError("period must cover time")
    new_hours = max((period_end - change_at).total_seconds() / 3600, 0)
    old_hours = total_hours - new_hours
    return round(old_price * old_hours / total_hours + new_price * new_hours / total_hours)
