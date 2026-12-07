# Module 5 Requirements: the four functions in links.py

**Goal:** Fill in the four functions in `links.py` so the desk can issue tamper-proof Approve/Reject links and record the manager's decision exactly once. Both guarantees are enforced in code — no AI call, no trust in what a URL says about itself.

---

## Functional requirements

### FR-1 — sign(payload, key)
Compute HMAC-SHA256 of `payload` encoded as UTF-8, using `key`, and return the result as 64 lower-case hex characters. Use `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` — pins the exact output for a known payload and key; asserts different payloads and different keys produce different signatures; asserts all characters are hex.

### FR-2 — make_token(claim_id, decision, expires_at, key)
Return the string `"{claim_id}.{decision}.{expires_at}.{signature}"` where signature is `sign()` called on the first three parts joined by dots.

**Test:** `test_a_good_link_works` — asserts the token starts with `"EXP-0035.approve."`, has exactly three dots, and that `check_token` returns `("ok", "EXP-0035", "approve")` for it.

### FR-3 — check_token(token, key, now)
Check in this order — form, signature, expiry — and return `(outcome, claim_id, decision)`:

1. **Form:** match against `r"(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})"`. If it doesn't match, return `("invalid", "", "")`.
2. **Signature:** reconstruct the payload from the first three parts and call `hmac.compare_digest()` — never `==` — to compare the token's signature against a freshly computed one. If they differ, return `("invalid", "", "")`.
3. **Expiry:** if `now >= expires_at`, return `("expired", claim_id, decision)`.
4. Otherwise return `("ok", claim_id, decision)`.

Why `compare_digest` matters: `==` stops comparing the moment it finds a mismatch. An attacker who can measure response time could try millions of forged signatures and learn character by character which ones are right. `compare_digest` always takes the same time regardless of where the mismatch is.

**Tests:** `test_a_good_link_works`, `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`, `test_an_expired_link_is_refused`.

### FR-4 — record_decision(conn, claim_id, new_status)
Execute one guarded UPDATE:
```sql
UPDATE claims SET status = ?, decided_by = 'manager'
WHERE claim_id = ? AND status = 'manager_review'
```
Return `True` if `cursor.rowcount == 1` (this click was first), `False` otherwise. Do not call `conn.commit()` — `approvals.py` manages the transaction.

Why one UPDATE and not read-then-write: if two clicks arrive at the same millisecond, both could pass a status read and both write. The single UPDATE is atomic: the database processes it as one operation, so only one of the two concurrent clicks can change the row.

**Tests:** `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, `test_a_claim_that_is_not_waiting_is_never_changed`.

---

## Guardrails (what must never happen)

| What must never happen | How code enforces it |
|---|---|
| A forged or altered link is accepted | Signature check with `hmac.compare_digest` refuses any token not signed with the desk's key |
| Timing attack reveals signature characters | `hmac.compare_digest` runs in constant time |
| A second click changes the decision | Single guarded UPDATE; `rowcount` of 0 means nothing changed |
| A race condition lets two simultaneous clicks both write | No read before the write; the WHERE clause is the guard |
| The signing key leaks into a commit | `data/approval.key` is in `.gitignore`; never printed or logged |

---

## What is not in scope
- `approvals.py`, `approval_pages.py`, or any other given file.
- The locked test file `tests/test_module5.py`.
- Any UI or database schema change.
