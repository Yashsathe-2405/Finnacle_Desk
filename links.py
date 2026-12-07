"""Module 5: signed Approve and Reject links, and "first click wins". Plain Python, no web code.

approvals.py (given) holds the secret key, stores each link's expiry and shows the pages;
it calls these four functions.

A token looks like:  EXP-0035.approve.1795755245.<signature>
  claim ID . decision (approve or reject) . expiry (seconds since 1970, UTC) . signature
The signature is HMAC-SHA256, written as 64 hexadecimal characters, made with the secret key
over the first three parts joined by dots ("EXP-0035.approve.1795755245").
"""

import hashlib
import hmac
import re
import sqlite3

# Compiled once; matches the exact token shape described in the docstring and approvals.py.
_TOKEN_RE = re.compile(r"^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$")


def sign(payload: str, key: bytes) -> str:
    """The HMAC-SHA256 of payload (as UTF-8) with key, as 64 lower-case hexadecimal characters."""
    return hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()


def make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str:
    """claim_id.decision.expires_at.signature, where the signature is sign() of the first three parts."""
    payload = f"{claim_id}.{decision}.{expires_at}"
    return f"{payload}.{sign(payload, key)}"


def check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]:
    """Check a token. Return (outcome, claim_id, decision).

    outcome is "invalid" (wrong form: claim IDs look like EXP-0035, the decision is approve or
    reject, the expiry is digits, the signature is 64 hex characters; or a signature that doesn't
    match), "expired" (now is at or after the expiry), or "ok". For "invalid", return "" for
    claim_id and decision. Compare signatures with hmac.compare_digest, never with ==, so the
    time taken doesn't reveal how many characters matched.
    """
    # Step 1 — form check. Until the regex matches we cannot trust any field.
    m = _TOKEN_RE.match(token)
    if not m:
        return "invalid", "", ""

    claim_id, decision, expiry_str, their_sig = m.group(1), m.group(2), m.group(3), m.group(4)

    # Step 2 — signature check (constant-time). We rebuild the payload from the
    # three fields we just extracted, sign it with our key, and compare.
    # Using compare_digest instead of == means the time taken is always the same,
    # so an attacker can't learn how many characters of their forged signature were right.
    payload = f"{claim_id}.{decision}.{expiry_str}"
    our_sig = sign(payload, key)
    if not hmac.compare_digest(our_sig, their_sig):
        return "invalid", "", ""

    # Step 3 — expiry check. We only trust the expiry after the signature has passed.
    if now >= int(expiry_str):
        return "expired", claim_id, decision

    return "ok", claim_id, decision


def record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool:
    """Record the manager's decision only if the claim is still waiting. Return True if this click was first.

    Use one guarded UPDATE: set status to new_status and decided_by to 'manager' WHERE the claim_id
    matches AND status is still 'manager_review'. The row count says whether it changed a row:
    1 means this click was first; 0 means someone already decided, and nothing changes.
    Don't commit: approvals.py runs this inside its own transaction.
    """
    # The WHERE clause is the atomic guard. If two clicks arrive at the same moment, SQLite's
    # BEGIN IMMEDIATE lock means only one can run this UPDATE while the other waits. The first
    # one changes the status away from 'manager_review', so the second UPDATE matches zero rows.
    cursor = conn.execute(
        "UPDATE claims SET status = ?, decided_by = 'manager' "
        "WHERE claim_id = ? AND status = 'manager_review'",
        (new_status, claim_id),
    )
    return cursor.rowcount == 1
