# CSV totals

`sum_column` in `totals.py` adds the `cents` column of a monthly account export. For a three-account file the total is short by the last account. Blank lines are not data. A column that is not in the header raises `KeyError`.

The sample that finance sent:

```csv
account,cents
acct-1,10
acct-2,20
acct-3,30
```

The total should be 60.

## Run the public tests

From the repo root:

```bash
python scripts/check.py csv_totals
```

Time box for practice: 15 minutes.
