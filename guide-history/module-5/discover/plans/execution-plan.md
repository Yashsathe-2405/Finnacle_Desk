# Module 5 Execution Plan

## Files that change
| File | What changes |
|---|---|
| `links.py` | Fill in the four functions — the only file touched |

## Files that do not change
All given files (`approvals.py`, `approval_pages.py`, `claims_store.py`, `handler.py`, and every earlier module's file), and the locked test file `tests/test_module5.py`.

## Steps, in order

1. **Add imports** at the top of `links.py`: `hashlib` and `hmac` from the standard library. `re` for the form check in `check_token()`. `sqlite3` is already imported in the stub.

2. **Fill in `sign(payload, key)`** — one line: `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`. The locked test pins the exact output for a known input, so this is not flexible.

3. **Fill in `make_token(claim_id, decision, expires_at, key)`** — build the payload string from the first three parts, call `sign()`, return all four joined by dots.

4. **Fill in `check_token(token, key, now)`** — three checks in order:
   - Form: match `r"(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})"` against the whole token. No match → `("invalid", "", "")`.
   - Signature: reconstruct the payload from parts 1–3, compute a fresh signature, compare with `hmac.compare_digest()`. Mismatch → `("invalid", "", "")`.
   - Expiry: `int(expiry_part) <= now` → `("expired", claim_id, decision)`.
   - All pass → `("ok", claim_id, decision)`.

5. **Fill in `record_decision(conn, claim_id, new_status)`** — one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`, read `cursor.rowcount`, return `True` if 1 else `False`. No `conn.commit()`.

## Tests
- `uv run pytest tests/test_module5.py` — all 9 locked tests must pass.
- `uv run pytest` — all earlier tests must still pass.
- `uv run approvals.py list` — shows RC-10 (Sneha, E013) waiting with Approve and Reject links; file it first if nothing is waiting.
- `uv run approvals.py decide "<approve link>"` — prints "Decision recorded: approved"; same command again prints "Decision already recorded".
- `uv run check.py` — every line PASS.

## What I will not build
- No changes to any given file.
- No new feature beyond the four functions.
