# Module 5 – Requirement Verification Questions

These questions are about the four functions in `links.py`.
Mark your answer on the `[Answer]:` line under each question.

---

## Q1 — `check_token`: what order should the checks run in?

The docstring says the outcome is "invalid" for wrong form or bad signature, and "expired" for a
valid token whose expiry is in the past. A token that is both malformed and expired should return
"invalid", not "expired", because we can't trust any field (including the expiry) until the
signature checks out.

A. Check form first, then signature, then expiry. **[Recommended — you can't trust the expiry time
   until you know the signature is valid; this also matches the locked test `test_an_expired_link_is_refused`,
   which uses a properly signed but expired token.]**
B. Check expiry first, then form, then signature.
C. Other (please describe).

[Answer]:A

---

## Q2 — `check_token`: what counts as valid form?

The docstring says: claim IDs look like EXP-0035, decision is approve or reject, expiry is digits,
signature is 64 hex characters. The token pattern in `approvals.py` is
`(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})`.

A. Use a regex that matches that exact pattern — `EXP-` followed by digits, a dot, `approve` or
   `reject`, a dot, 1–12 digits, a dot, exactly 64 lowercase hex characters. **[Recommended —
   directly implements the docstring, consistent with approvals.py's TOKEN_PATTERN, and the locked
   test `test_a_badly_formed_token_is_refused` covers "pay" as a decision and bare "nonsense".]**
B. Split on dots and check each part loosely (length checks only).
C. Other (please describe).

[Answer]:A

---

## Q3 — `sign`: encoding for the payload string

`hmac.new()` requires bytes. The payload is a plain ASCII string
(e.g. "EXP-0035.approve.1795755245"), but the rule says UTF-8.

A. Encode as UTF-8: `payload.encode("utf-8")`. **[Recommended — matches the docstring, and UTF-8
   is identical to ASCII for these characters, so both sides always agree.]**
B. Encode as ASCII.
C. Other (please describe).

[Answer]:A

---

## Q4 — `record_decision`: what should `decided_by` be set to?

The docstring says set `decided_by` to `'manager'`. `approvals.py`'s `status_words()` checks
`decided_by == "manager"` to show "approved by your manager".

A. Set `decided_by = 'manager'` in the UPDATE. **[Recommended — matches the docstring and the
   display logic in approvals.py.]**
B. Set `decided_by` to the decision string ("approved" or "rejected").
C. Other (please describe).

[Answer]:A

---

## Assumptions I am making (please correct any that are wrong)

1. `sign()` uses `hmac.new(key, payload.encode("utf-8"), "sha256").hexdigest()` — the locked test
   pins the exact output for a known input, so there is no flexibility here.
2. `make_token()` joins the first three parts with dots and appends the signature:
   `f"{claim_id}.{decision}.{expires_at}.{sign(...)}"`.
3. `check_token()` reconstructs the payload from the first three parts (before the last dot) and
   calls `hmac.compare_digest()` to compare the stored signature with a freshly computed one.
4. `record_decision()` uses `conn.execute()` with a WHERE clause that includes
   `status = 'manager_review'` and reads `cursor.rowcount` to determine whether a row was changed.
   It does not call `conn.commit()`.
5. The token's expiry check is `now >= expires_at` (at or after expiry means expired), matching
   the locked test which uses `NOW` as both the token expiry and the current time and expects "expired".


Go for it the assumptions are coorect 