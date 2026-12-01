# Job lease

A worker reserves a job, its lease expires, and a second worker reserves the same job. The first worker then reports success. The job disappears, including the second worker's lease.

`Queue` in `queue.py` is the whole system. `reserve(now, lease_for)` releases expired leases first and returns a new token. A lease is expired when `now >= lease_expires`. `ack(job_id, token)` removes the job only when `token` is the current lease. A stale token returns False and leaves the new lease in place. `nack(job_id, token)` puts the job back on the ready list and increments `attempts`, which starts at 0. `enqueue` returns the job id.

## Run the public tests

From the repo root:

```bash
python scripts/check.py job_lease
```

Time box: 45 minutes.
