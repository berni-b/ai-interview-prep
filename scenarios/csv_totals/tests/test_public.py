"""Public tests for the CSV totals ticket."""

from totals import sum_column


def test_three_row_export_includes_the_last_account() -> None:
    text = "account,cents\nacct-1,10\nacct-2,20\nacct-3,30\n"
    assert sum_column(text, "cents") == 60
