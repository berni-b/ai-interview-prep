# Cursor pagination

The feed drops posts. A client asks for the next page with the cursor from the previous response, and posts that share a `created_at` with the last post they already saw never appear. Distinct timestamps page correctly. The first page has no cursor. The last page is shorter than `limit` and has no next cursor. A cursor that is not `<iso-timestamp>|<id>` raises `ValueError`.

Items are dicts with `id` (string) and `created_at` (naive datetime). Order is `created_at`, then `id`. `limit` below 1 raises `ValueError`.

## Run the public tests

From the repo root:

```bash
python scripts/check.py cursor_pagination
```

Time box: 45 minutes.
