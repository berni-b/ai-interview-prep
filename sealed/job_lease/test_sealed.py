"""Hidden cases for job_lease. The checker prints counts only.

Loaded by path for the same reason as the public tests: the filename
queue.py would otherwise bind the standard-library module.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path


def _load_queue():
    root = os.environ.get("SCENARIO_ROOT")
    if not root:
        raise ImportError("SCENARIO_ROOT is not set")
    path = Path(root) / "queue.py"
    spec = importlib.util.spec_from_file_location("job_lease_queue_sealed", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    # dataclass looks the class's module up in sys.modules while the class
    # body is executing. Register the module before exec or that lookup is None.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


Queue = _load_queue().Queue


def test_expired_lease_can_be_reserved_again() -> None:
    queue = Queue()
    job_id = queue.enqueue("send-email")
    first = queue.reserve(now=0, lease_for=10)
    assert first is not None
    second = queue.reserve(now=10, lease_for=10)
    assert second is not None
    assert second["id"] == job_id
    assert second["token"] != first["token"]


def test_stale_token_does_not_remove_the_new_lease() -> None:
    queue = Queue()
    job_id = queue.enqueue("send-email")
    first = queue.reserve(now=0, lease_for=10)
    assert first is not None
    second = queue.reserve(now=10, lease_for=10)
    assert second is not None
    assert queue.ack(job_id, first["token"]) is False
    assert queue.reserve(now=11, lease_for=10) is None
    assert queue.ack(job_id, second["token"]) is True


def test_nack_requeues_and_bumps_attempts() -> None:
    queue = Queue()
    job_id = queue.enqueue("send-email")
    reserved = queue.reserve(now=0, lease_for=30)
    assert reserved is not None
    assert reserved["attempts"] == 0
    assert queue.nack(job_id, reserved["token"]) is True
    again = queue.reserve(now=1, lease_for=30)
    assert again is not None
    assert again["id"] == job_id
    assert again["attempts"] == 1
