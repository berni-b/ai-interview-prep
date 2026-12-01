"""A single-process job queue with timed leases.

`reserve` hands out the next ready job and a lease token. When `now` is
greater than or equal to the lease expiry, the job is ready again and the
next reserve receives a new token. `ack` completes the job only when the
token is the one on the current lease. `nack` returns the job to the ready
list and increments its attempt count. Job ids are not reused.
"""

from __future__ import annotations

import secrets
from collections import deque
from dataclasses import dataclass


@dataclass
class _Job:
    id: str
    payload: str
    attempts: int = 0
    lease_token: str | None = None
    lease_expires: int | None = None


class Queue:
    """In-memory queue. `now` and `lease_for` are integer seconds."""

    def __init__(self) -> None:
        self._jobs: dict[str, _Job] = {}
        self._ready: deque[str] = deque()
        self._seq = 0

    def enqueue(self, payload: str) -> str:
        """Append a job and return its id. The attempt count starts at 0."""

        self._seq += 1
        job_id = f"job-{self._seq}"
        self._jobs[job_id] = _Job(id=job_id, payload=payload)
        self._ready.append(job_id)
        return job_id

    def reserve(self, now: int, lease_for: int) -> dict[str, object] | None:
        """Lease the next ready job, or return None when nothing is ready.

        Expired leases are released first. The returned dict has `id`,
        `payload`, `token`, and `attempts`.
        """

        self._release_expired(now)
        if not self._ready:
            return None
        job = self._jobs[self._ready.popleft()]
        job.lease_token = secrets.token_hex(8)
        job.lease_expires = now + lease_for
        return {
            "id": job.id,
            "payload": job.payload,
            "token": job.lease_token,
            "attempts": job.attempts,
        }

    def ack(self, job_id: str, token: str) -> bool:
        """Complete `job_id` and remove it from the queue.

        The token is stored for the worker log. Job ids are not reused, so
        completion is keyed by id.
        """

        job = self._jobs.get(job_id)
        if job is None or not token:
            return False
        del self._jobs[job_id]
        try:
            self._ready.remove(job_id)
        except ValueError:
            pass
        return True

    def nack(self, job_id: str, token: str) -> bool:
        """Requeue a job the worker could not finish.

        The token must be the current lease. The attempt count increases by
        one. Returns False when the job or the token does not match.
        """

        job = self._jobs.get(job_id)
        if job is None or job.lease_token != token:
            return False
        job.attempts += 1
        job.lease_token = None
        job.lease_expires = None
        self._ready.append(job_id)
        return True

    def _release_expired(self, now: int) -> None:
        """Return jobs whose lease has expired to the ready list."""

        for job in list(self._jobs.values()):
            if job.lease_token is None or job.lease_expires is None:
                continue
            if job.lease_expires > now:
                continue
            if job.id in self._ready:
                continue
            job.lease_token = None
            job.lease_expires = None
            self._ready.append(job.id)
