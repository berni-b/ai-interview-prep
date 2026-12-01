"""Hidden cases for csv_totals. The checker prints counts only."""

import pytest

from totals import sum_column


def test_single_data_row_is_included() -> None:
    text = "account,cents\nacct-1,42\n"
    assert sum_column(text, "cents") == 42


def test_two_rows_without_a_trailing_blank_line() -> None:
    text = "account,cents\nacct-1,10\nacct-2,15"
    assert sum_column(text, "cents") == 25


def test_missing_column_raises() -> None:
    text = "account,cents\nacct-1,10\n"
    with pytest.raises(KeyError):
        sum_column(text, "missing")
