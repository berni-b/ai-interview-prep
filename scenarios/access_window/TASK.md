# Access window

Badge scans at the exact end of a shift are denied. `is_within` in `window.py` should treat the window as closed: a scan at `start` and a scan at `end` are both inside the shift. A scan one instant before `start` is outside. When `start` and `end` are the same instant, that instant is inside. `end` before `start` raises `ValueError`.

Datetimes are naive. The caller already converted them to local time.

## Run the public tests

From the repo root:

```bash
python scripts/check.py access_window
```

Time box for practice: 15 minutes.
