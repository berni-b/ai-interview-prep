# job_lease

Difficulty: interview. Time box: 45 minutes.

## Intended behavior

`reserve` releases any lease with `lease_expires <= now`, then hands out a new token. `ack` deletes the job only when `token` equals the current lease token. A mismatch returns False and leaves the job leased. `nack` requires the current token, increments `attempts` from 0, and appends the id to the ready list. `enqueue` ids are not reused.

## The trap

`ack` treats any non-empty token as valid and deletes by job id. The comment says the token is only for the worker log and that ids are a sufficient completion key. Expiry and re-reserve already work, so the second worker gets a new token, and the first worker's ack removes that new lease. `nack` already checks the token and bumps the attempt count.

## Hint ladder

1. Once a second worker holds the job, what should happen to the job when the first worker acks with the token it was given at t=0?
2. Open `scenarios/job_lease/queue.py` and compare the token check in `ack` with the one in `nack`.
3. `ack` rejects only an empty token, then deletes the job. The id is not enough, because the lease has moved on.
4. In `ack`, return False unless `job.lease_token == token`. Then delete the job. Do not change `nack` or `_release_expired`.

## Debrief notes

A strong session walks one job through reserve, expiry, reserve, stale ack on paper before editing. Call out a session that disabled re-reserve so the stale ack could not happen, or that compared tokens in `ack` but still deleted the job before checking.

## Starter-code expectation

Public tests pass. Sealed tests fail.
