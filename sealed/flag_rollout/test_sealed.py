"""Hidden cases for flag_rollout. The checker prints counts only."""

from __future__ import annotations

import json
import os
import subprocess
import sys

from flags import enabled


def test_same_user_agrees_across_calls() -> None:
    flags = {"beta": {"percent": 50}}
    assert enabled(flags, "beta", "user-7") == enabled(flags, "beta", "user-7")


def test_same_users_agree_across_processes() -> None:
    assert _assignments("11") == _assignments("29")


def test_zero_percent_is_always_off() -> None:
    assert enabled({"beta": {"percent": 0}}, "beta", "user-7") is False


def test_full_percent_is_always_on() -> None:
    assert enabled({"beta": {"percent": 100}}, "beta", "user-7") is True


def test_unknown_flag_is_off() -> None:
    assert enabled({}, "beta", "user-7") is False


def _assignments(seed: str) -> list[bool]:
    """Evaluate the live path in a fresh interpreter with a fixed hash seed.

    A bucket derived from Python's builtin hash changes when the seed
    changes. A bucket derived from the user id alone does not.
    """

    script = (
        "import json\n"
        "from flags import enabled\n"
        "flags = {'beta': {'percent': 50}}\n"
        "users = [f'user-{i}' for i in range(40)]\n"
        "print(json.dumps([enabled(flags, 'beta', user) for user in users]))\n"
    )
    env = os.environ.copy()
    env["PYTHONHASHSEED"] = seed
    completed = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )
    return json.loads(completed.stdout)
