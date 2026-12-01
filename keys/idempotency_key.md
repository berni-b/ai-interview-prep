# idempotency_key

Difficulty: interview. Time box: 45 minutes.

## Intended behavior

Store a record only after the gateway returns a receipt. A replay of that key and amount returns the receipt and does not call the gateway. `ChargeError` leaves the key unused, so the retry calls the gateway again. The same key with a different amount, once a receipt is stored, raises `ConflictError`. An unknown key is a new charge.

## The trap

`charge` writes the key before the gateway call, then `save`s the `ChargeError` onto that record. The retry sees the stored error and raises it without calling the gateway. The comment describes the early write as protection against an in-flight duplicate. The ticket does not require in-flight dedupe. The success replay, the conflict check, and the unknown-key path already behave.

## Hint ladder

1. After the first call raises `ChargeError`, should that key look used or unused to the retry?
2. Open `scenarios/idempotency_key/charge.py` and follow what is written to the store on the failure path.
3. The key is inserted before the gateway returns, and the error is saved on it, so the retry treats a transient failure as a final result.
4. Call the gateway first. `save` the amount and receipt only when it returns. Do not store `ChargeError`. Keep the conflict check for a stored receipt whose amount differs.

## Debrief notes

A strong session adds a failing public test for the timeout-then-retry before editing, or traces one key through `MemoryStore` on paper. Call out a session that cleared the error on read but left the pre-insert in place, so a failed attempt still occupies the key, or that returned the stored error as a receipt.

## Starter-code expectation

Public tests pass. Sealed tests fail.
