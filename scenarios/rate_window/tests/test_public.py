"""Public tests for the rate-window ticket. Stays under the limit."""

from limiter import Limiter


def test_requests_under_the_limit_are_allowed() -> None:
    limiter = Limiter(limit=5, window_seconds=60)
    assert limiter.allow("user", 0) is True
    assert limiter.allow("user", 10) is True
    assert limiter.allow("user", 20) is True
