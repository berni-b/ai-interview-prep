# AI interview prep

Practice for an AI-assisted coding round inside Grok Build. Each scenario is a small Python service and a ticket. You work in two chats:

- **Coding chat.** A normal agent session. It can read the scenario, edit code, and run the public tests. It is not given the answer.
- **Facilitator chat.** A second session with the facilitator rule attached. It runs interview mode or Socratic mode from the answer key.

The split matters. One chat cannot be both the assistant you are learning to drive and the interviewer who knows the trap. If the coding agent opens `keys/` or `sealed/`, the round is over. Those directories are on disk on purpose; the seal is the rule plus the checker, not encryption.

## Setup

Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Run a scenario

List the tickets:

```bash
python scripts/check.py
```

Public tests print normal pytest output. From the repo root:

```bash
python scripts/check.py retry_backoff
```

Sealed tests print only passed and failed counts. Names and assertion text stay hidden, because those would point at the case.

```bash
python scripts/check.py retry_backoff --sealed
```

Easy starter code fails the public suite and the sealed suite. Interview starter code passes the public suite and fails the sealed suite. `--all` runs every scenario and is there so the starter code can be checked, not as a scoreboard.

## How to practice

1. Open a coding chat, point it at one directory under `scenarios/`, and ask it to work from that folder's `TASK.md`. The coding-assistant rule applies while those files are in context. It may run the public checker. It should not pass `--sealed` unless you typed that yourself.
2. Open a second chat and attach the **Interview and Socratic facilitator** rule. Start it with one of:
   - `interview, scenario retry_backoff`
   - `socratic, scenario cursor_pagination`
3. Use a new facilitator chat per scenario so the previous answer key is not still in the thread.
4. Say `debrief` when you want the facilitator to score the session. Paste the diff and the prompts you sent to the coding chat.

Interview mode restates the ticket, asks for a plan, and then answers requirement questions only. Easy tickets use a 15-minute box. Interview tickets use 45 minutes. Socratic mode coaches one hint at a time and defaults to a question. The patch comes last, and only if you ask.

## Scenarios

Three of the ten are easy practice (30%). Seven are full interview difficulty (70%).

### Easy

| Scenario | Ticket |
| --- | --- |
| `retry_backoff` | A call configured for three attempts stops after two. |
| `csv_totals` | The monthly export total is short by the last account. |
| `access_window` | A badge scan at the exact end of a shift is denied. |

### Interview

| Scenario | Ticket |
| --- | --- |
| `cursor_pagination` | A feed page skips posts that share a timestamp with the cursor. |
| `idempotency_key` | Retrying a charge after a timeout never produces a payment. |
| `rate_window` | A client gets an extra request on the next window boundary. |
| `webhook_signature` | Valid partner webhooks are rejected, and a stale one is accepted. |
| `job_lease` | A job vanishes after a worker that lost its lease reports success. |
| `flag_rollout` | The same user sees a flag in one process and not in another. |
| `invoice_proration` | A mid-day plan change bills that calendar day at the old price. |

## Layout

```text
scenarios/<id>/     code, TASK.md, and public tests
keys/<id>.md        answer key for the facilitator chat
sealed/<id>/        hidden tests
scripts/check.py    public output, or sealed counts
facilitator/        interview and Socratic protocol
```

## License

MIT. See [LICENSE](LICENSE).
