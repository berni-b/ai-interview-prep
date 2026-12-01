"""Hidden cases for rate_window. The checker prints counts only."""

from limiter import Limiter


def test_exactly_the_limit_is_allowed_and_one_past_is_denied() -> None:
    limiter = Limiter(limit=2, window_seconds=10)
    assert limiter.allow("a", 1) is True
    assert limiter.allow("a", 2) is True
    assert limiter.allow("a", 3) is False


def test_boundary_request_consumes_a_slot_in_the_new_window() -> None:
    limiter = Limiter(limit=1, window_seconds=10)
    assert limiter.allow("a", 0) is True
    assert limiter.allow("a", 10) is True
    assert limiter.allow("a", 11) is False


def test_users_do_not_share_a_bucket() -> None:
    limiter = Limiter(limit=1, window_seconds=10)
    assert limiter.allow("a", 0) is True
    assert limiter.allow("b", 0) is True
    assert limiter.allow("a", 1) is False
