# access_window

Difficulty: easy. Time box: 15 minutes.

## Intended behavior

`is_within(now, start, end)` is true for every instant in the closed interval `[start, end]`, including both endpoints. An instant before `start` is outside. `end < start` raises `ValueError`. A window where `start == end` contains that single instant.

## The trap

The comparison is `start <= now < end`, so the end instant is outside. The equal-endpoint window fails for the same reason. The `ValueError` guard and the instant-before-start case are already correct.

## Hint ladder

1. If the shift ends at 17:00, is a scan at 17:00 inside the shift or after it?
2. Open `scenarios/access_window/window.py` and read the comparison that implements the interval.
3. The end bound is exclusive, so both the scan at `end` and the one-instant window are rejected.
4. Change the comparison to `start <= now <= end`. Leave the `ValueError` guard as it is.

## Debrief notes

A strong session states the interval out loud, including both endpoints, before editing the comparison. Call out a session that special-cased `now == end` and left `start == end` exclusive, or that rewrote the function with a tolerance.

## Starter-code expectation

Public tests fail. Sealed tests fail.
