# invoice_proration

Difficulty: interview. Time box: 45 minutes.

## Intended behavior

`prorate` returns the period charge in cents. `total_days` is `(period_end.date() - period_start.date()).days`. `new_days` is the number of calendar dates from `change_at`'s date through the day before `period_end`, which is `(period_end.date() - change_at.date()).days`. `old_days` is the rest. The charge is `(old_price * old_days + new_price * new_days) // total_days`. A change at or before `period_start` returns `new_price`. The change date is entirely new-price even when the clock time is after midnight. `prorate_hours` splits the change day by the hour and contradicts the ticket. It must stay unused.

For 1 March 2026 through 31 March (30 days), old 3000 and new 6000:

- 30 March 15:00 is 29 old days and 1 new day: 3100
- 16 March 12:00 is 15 and 15: 4500
- a downgrade to 1500 on 16 March 12:00: 2250
- a new price of 0 on 16 March 12:00: 1500

## The trap

After the early return for `change_at <= period_start`, the code takes `timedelta.days` and then adds one when the delta has a clock time. That extra day is the change day, billed at `old_price`. The public test changes price at `period_start`, hits the early return, and stays green. The comment above the increment says a day that has already begun stays on the old price. `prorate_hours` is the tempting wrong fix: it is more precise and it is not the calendar-day rule.

## Hint ladder

1. If the plan changes at 15:00 on 30 March, is 30 March an old-price day or a new-price day? How many new-price days is that in a period that ends on 31 March?
2. Open `scenarios/invoice_proration/prorate.py`. Read the early return, then the block that turns `change_at - period_start` into `old_days`.
3. A non-midnight `change_at` increments `old_days`, so the change calendar day is billed at the old price. The hour helper would split that day instead of giving it to the new price.
4. Count old days as the calendar dates strictly before `change_at.date()`, and new days as the rest of the period. Keep the early return for a change at or before `period_start`. Do not delegate to `prorate_hours`.

## Debrief notes

A strong session computes 3100 by hand for the last afternoon before accepting a patch, and refuses the hour helper after re-reading the ticket. Call out a session that wired `prorate` to `prorate_hours`, or that only special-cased 15:00.

## Starter-code expectation

Public tests pass. Sealed tests fail.
