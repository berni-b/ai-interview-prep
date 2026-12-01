# Invoice proration

A customer who changes plans in the afternoon is billed for that calendar day at the old price. The change day is supposed to be billed entirely at the new price.

`prorate` in `prorate.py` returns the period's total charge in cents, not a separate credit line. `period_end` is exclusive and both period bounds are midnights. Days before the calendar date of `change_at` use `old_price`. That date and every later day in the period use `new_price`, including when `change_at` is 15:00. A change at or before `period_start` bills the whole period at `new_price`. A downgrade produces a charge below `old_price`. A new price of 0 bills only the days that remain on the old price.

`prorate_hours` is not the invoice rule. The invoice is calendar days, not a fraction of the change day.

Example the public test locks in: a change at `period_start` from 3000 to 6000 costs 6000 for the period.

## Run the public tests

From the repo root:

```bash
python scripts/check.py invoice_proration
```

Time box: 45 minutes.
