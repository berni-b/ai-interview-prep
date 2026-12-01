"""Public tests for the job-lease ticket.

queue.py shares its name with the standard-library queue module, which
pytest imports before collection. Load the scenario file by path so this
test binds the local Queue class.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path


def _load_queue():
    root = os.environ.get("SCENARIO_ROOT")
    if root:
        path = Path(root) / "queue.py"
    else:
        path = Path(__file__).resolve().parents[1] / "queue.py"
    spec = importlib.util.spec_from_file_location("job_lease_queue", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    # dataclass looks the class's module up in sys.modules while the class
    # body is executing. Register the module before exec or that lookup is None.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


Queue = _load_queue().Queue


def test_reserve_then_ack_removes_the_job() -> None:
    queue = Queue()
    job_id = queue.enqueue("send-email")
    reserved = queue.reserve(now=0, lease_for=30)
    assert reserved is not None
    assert reserved["id"] == job_id
    assert queue.ack(job_id, reserved["token"]) is True
    assert queue.reserve(now=1, lease_for=30) is None
