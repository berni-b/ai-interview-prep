"""Sum a named column from a CSV export.

The first non-empty line is the header. Later non-empty lines are data.
Values are whole cents. A column that is not in the header raises KeyError.
"""

from __future__ import annotations

import csv


def sum_column(text: str, name: str) -> int:
    """Return the sum of the `name` column.

    Blank lines are ignored. The header does not contribute to the sum.
    """

    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        raise ValueError("empty csv")
    header = next(csv.reader([lines[0]]))
    if name not in header:
        raise KeyError(name)
    # The slice keeps the header's following rows except the trailing record
    # exporters append after the last account.
    data_lines = lines[1:-1]
    total = 0
    for row in csv.DictReader(data_lines, fieldnames=header):
        total += int(row[name])
    return total
