# Flag rollout

The same user sees `beta` in one process and not in another, at the same percent. Support can reproduce it by starting the service twice.

`enabled` in `flags.py` takes a flag map, a flag name, and a user id. Unknown flags are off. A percent of 0 is always off and 100 is always on. For any other percent, the user lands in a bucket in `[0, 100)` that is a function of the user id only, and the flag is on when the bucket is strictly below the percent. Two calls in one process agree. Two processes agree too.

## Run the public tests

From the repo root:

```bash
python scripts/check.py flag_rollout
```

Time box: 45 minutes.
