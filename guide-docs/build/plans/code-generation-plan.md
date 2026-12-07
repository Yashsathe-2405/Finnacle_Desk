# Module 5 Code Generation Plan

One file changes: `links.py`. Steps below are in the order they will be written.

---

- [x] **Step 1 — Add imports**
  Add `hashlib` and `hmac` to the existing `import sqlite3` line. Add `import re` for the form check.
  ```python
  import hashlib
  import hmac
  import re
  import sqlite3
  ```

- [x] **Step 2 — Fill in `sign(payload, key)`**
  One line. `hmac.new` takes the key, the message as bytes, and the digest algorithm.
  ```python
  return hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()
  ```
  Why this exact call: the locked test asserts the hex output for `"EXP-0035.approve.1800172800"` with
  key `b"k" * 32` equals `"c4cc7040..."`. Any other encoding or algorithm produces a different value.

- [x] **Step 3 — Fill in `make_token(claim_id, decision, expires_at, key)`**
  Build the payload from the first three fields, sign it, append the signature.
  ```python
  payload = f"{claim_id}.{decision}.{expires_at}"
  return f"{payload}.{sign(payload, key)}"
  ```

- [x] **Step 4 — Fill in `check_token(token, key, now)`**
  Three checks in order. Use a compiled regex that matches the token's exact shape.
  ```python
  _TOKEN_RE = re.compile(r"^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$")

  def check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]:
      m = _TOKEN_RE.match(token)
      if not m:
          return "invalid", "", ""
      claim_id, decision, expiry_str, their_sig = m.group(1), m.group(2), m.group(3), m.group(4)
      payload = f"{claim_id}.{decision}.{expiry_str}"
      our_sig = sign(payload, key)
      if not hmac.compare_digest(our_sig, their_sig):
          return "invalid", "", ""
      if now >= int(expiry_str):
          return "expired", claim_id, decision
      return "ok", claim_id, decision
  ```
  Why `compare_digest` and not `==`: Python's `==` short-circuits on the first mismatched character.
  An attacker who can send many forged tokens and measure response time could learn character by
  character how close their guess is. `compare_digest` always takes the same time, so timing
  reveals nothing.

  Why form before signature: until the signature is verified we cannot trust any field in the
  token — including the expiry. Checking form first also avoids passing garbage to `int()`.

- [x] **Step 5 — Fill in `record_decision(conn, claim_id, new_status)`**
  One UPDATE. The WHERE clause is the guard: if the row's status is already something other than
  `'manager_review'`, the UPDATE touches zero rows and `rowcount` is 0.
  ```python
  def record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool:
      cursor = conn.execute(
          "UPDATE claims SET status = ?, decided_by = 'manager' "
          "WHERE claim_id = ? AND status = 'manager_review'",
          (new_status, claim_id),
      )
      return cursor.rowcount == 1
  ```
  Why no commit: `approvals.py` opens a `BEGIN IMMEDIATE` transaction before calling this function
  and commits or rolls back after. If this function committed, it would end the transaction early
  and leave `approvals.py`'s own UPDATE to `approval_requests` outside the transaction.

  Why one UPDATE and not read-then-write: SQLite's `BEGIN IMMEDIATE` holds a write lock for the
  whole transaction, so two concurrent clicks cannot both see `'manager_review'` and both write.
  The WHERE clause is the definitive guard regardless.

---

## Why each safety choice is correct

| Rule | Mechanism | What goes wrong without it |
|---|---|---|
| `hmac.compare_digest` not `==` | Constant-time comparison | Timing attack: attacker learns signature characters one by one |
| Form check before signature | Regex first | Garbage input reaches `int()` or `sign()` before it's rejected |
| Signature before expiry | Verify then trust | An attacker could craft a token with a past expiry and get "expired" instead of "invalid", leaking that the form is valid |
| One guarded UPDATE | Atomic WHERE clause | Read-then-write race: two simultaneous clicks both pass the read and both write |
| No commit in `record_decision` | Let caller own the transaction | Partial writes: `approval_requests` update would be outside the transaction |
