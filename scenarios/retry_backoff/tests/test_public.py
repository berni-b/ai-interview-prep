"""Public tests for the retry ticket."""

from retry import RetryableError, call_with_retry


def test_uses_every_configured_attempt() -> None:
    calls = {"n": 0}

    def fn() -> None:
        calls["n"] += 1
        raise RetryableError("down")

    try:
        call_with_retry(fn, attempts=3, delays=[0, 0], sleep=lambda _delay: None)
    except RetryableError:
        pass
    else:
        raise AssertionError("expected RetryableError once the budget is spent")

    assert calls["n"] == 3
