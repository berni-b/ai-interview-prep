"""Public tests for flag rollout. These cover a full rollout and a disabled one."""

import flags
from flags import enabled


def test_full_rollout_is_on(monkeypatch) -> None:
    monkeypatch.setattr(flags, "_bucket", lambda _user_id: 0)
    assert enabled({"new_nav": {"percent": 100}}, "new_nav", "user") is True


def test_zero_percent_is_off(monkeypatch) -> None:
    monkeypatch.setattr(flags, "_bucket", lambda _user_id: 99)
    assert enabled({"new_nav": {"percent": 0}}, "new_nav", "user") is False
