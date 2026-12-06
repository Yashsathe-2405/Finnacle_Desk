# Module 4 Execution Plan

## Files that change
| File | What changes |
|---|---|
| `claim_rules.py` | Fill in `decide_claim()` — the only file touched |

## Files that do not change
All given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `app_now.py`), the locked test file `tests/test_module4.py`, and every earlier module's file.

## Steps, in order

1. **Build the duplicate-lookup set** from `earlier_claims`. For each entry, normalise the vendor (lowercase, collapse all runs of whitespace to one space, strip leading/trailing spaces) and parse `expense_date` with `date.fromisoformat()`. Store `(normalised_vendor, expense_date_as_date)` in a set. Cost: one pass over `earlier_claims`, O(n) time and space.

2. **Run FIN-001** (meal limit). Look up `rules["meal_limit"].get(claim["grade"])`. If the grade is missing or the amount exceeds the limit, mark the check failed. If the grade is present and amount ≤ limit, mark passed.

3. **Run FIN-003** (deadline). Parse `claim["expense_date"]` with `date.fromisoformat()`. Compute `(today - expense_date).days`. If > `rules["max_age_days"]`, mark failed; otherwise passed.

4. **Run FIN-008** (duplicate). Normalise `claim["vendor"]` and parse `claim["expense_date"]` the same way. Test membership in the set built in step 1. Mark passed or failed.

5. **Determine decision and decided_by** from the three check results, in priority order: FIN-008 fail → `refused / FIN-008`; FIN-003 fail → `refused / FIN-003`; FIN-001 fail → `manager_review / ""`; all pass → `approved / AUTO-001`.

6. **Return** `{"decision": ..., "decided_by": ..., "checks": [fin001_check, fin003_check, fin008_check]}`.

## Tests
- Run `uv run pytest tests/test_module4.py` — all 11 locked tests must pass.
- Run `uv run pytest` — all earlier module tests must still pass.
- Run the end-to-end check: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` — expect "Approved automatically (AUTO-001)".
- Run `uv run check.py` — every line must pass.

## What I will not build
- No changes to any given file.
- No new feature beyond `decide_claim()`.
- No extra test file (the locked tests are sufficient; I will suggest one if I spot a gap).
