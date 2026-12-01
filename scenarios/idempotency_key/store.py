"""In-memory store for idempotency records.

A record is a dict with `amount`, `result`, and `error`. `get` and
`put_if_absent` return copies so a caller cannot change a stored record
without going through `save`.
"""

from __future__ import annotations


class MemoryStore:
    """Process-local map of idempotency key to charge record."""

    def __init__(self) -> None:
        self._records: dict[str, dict] = {}

    def get(self, key: str) -> dict | None:
        """Return a copy of the record, or None when the key is unknown."""

        record = self._records.get(key)
        if record is None:
            return None
        return dict(record)

    def put_if_absent(self, key: str, record: dict) -> tuple[dict, bool]:
        """Store `record` when `key` is free.

        Returns the stored copy and True when this call inserted it, or the
        existing copy and False when the key was already present.
        """

        existing = self._records.get(key)
        if existing is not None:
            return dict(existing), False
        self._records[key] = dict(record)
        return dict(self._records[key]), True

    def save(self, key: str, record: dict) -> None:
        """Replace the record for `key`. The key must already exist."""

        if key not in self._records:
            raise KeyError(key)
        self._records[key] = dict(record)
