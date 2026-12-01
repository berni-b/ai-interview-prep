# flag_rollout

Difficulty: interview. Time box: 45 minutes.

## Intended behavior

`enabled` returns False for an unknown flag, False at percent 0, and True at percent 100 or more. Otherwise it is True when `_bucket(user_id) < percent`. `_bucket` is sha256 of the user id, modulo 100, so the same id produces the same bucket in every process. The public tests monkeypatch `_bucket` and only assert the 0 and 100 short-circuits, which never call it.

## The trap

The live path uses `hash(user_id) % 100` and never calls `_bucket`. Builtin `hash` is salted per process (`PYTHONHASHSEED`), so the same user flips across processes. The comment describes that as stability because two calls in one process agree. The docstring on `enabled` says bucketing is stable for a user id, which is the real requirement.

## Hint ladder

1. What has to be true of the bucket function for two processes, started with different hash seeds, to give user-7 the same answer at 50 percent?
2. Open `scenarios/flag_rollout/flags.py`. See what `enabled` calls after the 0 and 100 branches, and what `_bucket` does.
3. `enabled` uses builtin `hash`, which changes when the process salt changes. `_bucket` is the stable function and it is unused on the live path. The public monkeypatch never reaches it.
4. Return `_bucket(user_id) < percent` for the partial-rollout branch. Leave the 0, 100, and unknown-flag branches as they are.

## Debrief notes

A strong session notices the patched tests never force a partial percent, then reads the live return. Call out a session that deleted `_bucket` and documented "flags are best-effort", or that only asserted two in-process calls and called that stable.

## Starter-code expectation

Public tests pass. Sealed tests fail.
