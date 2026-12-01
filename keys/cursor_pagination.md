# cursor_pagination

Difficulty: interview. Time box: 45 minutes.

## Intended behavior

Pages follow `(created_at, id)` order. The cursor names the last item returned, and the next page is every item strictly after that pair. Two posts with the same `created_at` and different ids are both returned, the lower id first. An empty cursor is the first page. The last page is shorter than `limit` and carries no next cursor. A token that is not `<iso-timestamp>|<id>` raises `ValueError`. `limit < 1` raises `ValueError`.

## The trap

`page.py` keeps items with `created_at > cursor_time` and ignores the id in the cursor, so a sibling with the same timestamp is skipped. The comment in `page.py` and the docstring in `cursor.py` both claim timestamps are unique. `decode_cursor` also swallows a bad token and returns `datetime.min`, so a malformed cursor yields a page instead of `ValueError`.

## Hint ladder

1. If two posts were created in the same instant and the client has already seen the one with the lower id, what has to be true of the cursor for the other post to appear?
2. Open `scenarios/cursor_pagination/page.py` and `scenarios/cursor_pagination/cursor.py`. Compare the filter to the sort key.
3. The filter uses only the timestamp, and a token that fails to parse is treated as the start of time.
4. Keep a row when its `(created_at, id)` is strictly greater than the cursor pair. Raise `ValueError` from `decode_cursor` when the token does not split into an ISO timestamp and an id.

## Debrief notes

A strong session writes a two-item tie before changing the filter, and runs the public suite so the distinct-timestamp pages stay green. Call out a session that sorted by id alone, or that "fixed" malformed cursors by returning an empty page with no error.

## Starter-code expectation

Public tests pass. Sealed tests fail.
