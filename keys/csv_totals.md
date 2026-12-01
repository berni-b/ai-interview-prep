# csv_totals

Difficulty: easy. Time box: 15 minutes.

## Intended behavior

`sum_column` sums every data row in the named column. `splitlines()` already drops a trailing newline, so the last non-empty line is data, not a footer. A header that does not contain the column raises `KeyError`. An empty document raises `ValueError`.

## The trap

After the blank lines are removed, the data slice is `lines[1:-1]`. That drops the last account. The comment above the slice claims exporters append a trailing record. They do not. The header check is already correct, so a missing column still raises.

## Hint ladder

1. For a file whose last line is `acct-3,30`, is that line a data row or a footer `splitlines()` left behind?
2. Open `scenarios/csv_totals/totals.py` and look at how data lines are chosen after the header.
3. `lines[1:-1]` discards the last data row. A one-row file therefore sums to 0.
4. Sum `lines[1:]`. Keep the `KeyError` when `name` is absent from the header.

## Debrief notes

A strong session prints the three lines and predicts the total before editing. Call out a session that special-cased a trailing newline instead of summing every data row, or that removed the `KeyError`.

## Starter-code expectation

Public tests fail. Sealed tests fail.
