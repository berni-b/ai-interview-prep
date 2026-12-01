"""Hidden cases for retry_backoff. The checker prints counts only."""

from retry import NonRetryableError, RetryableError, call_with_retry


def test_permanent_errors_are_not_retried() -> None:
    calls = {"n": 0}

    def fn() -> None:
        calls["n"] += 1
        raise NonRetryableError("nope")

    try:
        call_with_retry(fn, attempts=4, delays=[1, 1, 1], sleep=lambda _delay: None)
    except NonRetryableError:
        pass
    else:
        raise AssertionError("permanent failure must propagate")

    assert calls["n"] == 1


def test_delay_is_applied_between_attempts() -> None:
    events: list[object] = []

    def fn() -> str:
        events.append("call")
        if sum(1 for event in events if event == "call") < 2:
            raise RetryableError("again")
        return "ok"

    def sleeper(delay: float) -> None:
        events.append(("sleep", delay))

    result = call_with_retry(fn, attempts=3, delays=[5, 9], sleep=sleeper)
    assert result == "ok"
    assert events == ["call", ("sleep", 5), "call"]
