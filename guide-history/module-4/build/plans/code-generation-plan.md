# Module 4 Code Generation Plan

One file changes: `claim_rules.py`. Everything below goes inside `decide_claim()`.

---

## Steps

- [ ] **Step 1 — Helper: normalise a vendor string**
  Write an inline expression (or one-liner) that lowercases the string and collapses all runs of whitespace to a single space, with leading/trailing spaces stripped. Used in steps 2 and 4.
  ```python
  import re
  def _norm(v: str) -> str:
      return re.sub(r"\s+", " ", (v or "").strip()).lower()
  ```
  Place this as a module-level private helper above `decide_claim()`, so both the set-build and the lookup call the same function.

- [ ] **Step 2 — Build the duplicate-lookup set**
  One pass over `earlier_claims`. For each entry parse `expense_date` with `date.fromisoformat()` and normalise the vendor. Add `(_norm(c["vendor"]), date.fromisoformat(c["expense_date"]))` to a set called `seen`.

- [ ] **Step 3 — FIN-001 check (meal limit)**
  Look up `rules["meal_limit"].get(claim["grade"])`. Two cases:
  - Grade not found (None): `passed = False`, `checked` says the grade is not on the rule card.
  - Grade found: compare `claim["amount"] <= limit`. `checked` quotes the amount, limit, and grade in plain English (e.g. `"₹1,200 against limit ₹2,500 for grade 3"`).
  Build the check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": ..., "passed": ...}`.

- [ ] **Step 4 — FIN-003 check (deadline)**
  Parse `claim["expense_date"]` with `date.fromisoformat()`. Compute `age = (today - expense_date).days`. Compare `age <= rules["max_age_days"]`. `checked` quotes the expense date, today, the age in days, and the limit (e.g. `"2026-11-09 is 30 days before 2026-12-09, limit 30 days"`).
  Build the check dict: `{"rule_id": "FIN-003", "name": "Submitted within 30 days", "checked": ..., "passed": ...}`.

- [ ] **Step 5 — FIN-008 check (duplicate)**
  Normalise `claim["vendor"]` and parse `claim["expense_date"]` to a date. Test `(_norm(claim["vendor"]), expense_date) in seen`. `checked` quotes the normalised vendor and date (e.g. `"cafe aroma on 2026-12-07"`).
  Build the check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": ..., "passed": ...}`.

- [ ] **Step 6 — Determine decision and decided_by**
  Read the three `passed` values in priority order:
  ```
  if not fin008["passed"]:   decision, decided_by = "refused",        "FIN-008"
  elif not fin003["passed"]: decision, decided_by = "refused",        "FIN-003"
  elif not fin001["passed"]: decision, decided_by = "manager_review", ""
  else:                      decision, decided_by = "approved",       "AUTO-001"
  ```

- [ ] **Step 7 — Return the result**
  ```python
  return {"decision": decision, "decided_by": decided_by,
          "checks": [fin001, fin003, fin008]}
  ```
  Checks are always in the order FIN-001, FIN-003, FIN-008 — matching what the locked test asserts.

---

## Why each choice is safe

| Choice | Reason |
|---|---|
| `_norm()` module-level helper | Both set-build and lookup use identical normalisation — no chance of a mismatch. |
| Set of `(vendor, date)` pairs | O(1) lookup however many earlier claims exist. |
| `date.fromisoformat()` | Compares dates as calendar values, not as strings. `"2026-11-08" < "2026-11-09"` happens to be true as strings too, but the rules say use dates. |
| All three checks always run | Complete audit trail; `test_a_claim_that_passes_all_three_rules_is_approved` asserts all three rule IDs appear. |
| "approved" only when all three pass | Satisfies the guardrail: nothing not clearly fine reaches approval. |
