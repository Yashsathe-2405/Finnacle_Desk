# Module 4 – Requirement Verification Questions

These questions are about `decide_claim()` in `claim_rules.py`.
Mark your answer on the `[Answer]:` line under each question.

---

## Q1 — FIN-001: what should happen when a claim is exactly at the meal limit?

The docstring says "at or under the limit passes". The test `test_exactly_at_the_meal_limit_passes` confirms this. I am treating ≤ as passing.

A. ≤ limit → passes (the check is `passed: True`). **[Recommended — matches the docstring and the test.]**
B. < limit → passes, = limit → manager review.
C. Other (please describe).

[Answer]:A

---

## Q2 — FIN-008 duplicate check: which `expense_date` field do `earlier_claims` use?

`claims_store.get_claims_for()` returns rows from the SQLite `claims` table. Each row has an `expense_date` column (a text string in `YYYY-MM-DD` format). The docstring says to build a set of `(vendor, date)` pairs and compare dates as `datetime.date`, so I need to parse that string.

A. Parse the string with `date.fromisoformat(row["expense_date"])` for every row. **[Recommended — matches the "compare as dates" rule.]**
B. Keep expense_date as a string and compare as text (both sides are `YYYY-MM-DD` so string comparison works, but the rules say to use `datetime.date`).
C. Other (please describe).

[Answer]:A

---

## Q3 — `checked` field wording: how specific does it need to be?

The test only checks `check["checked"]` is truthy (non-empty) and is an `isinstance(str)`. But `claim_decision.py` shows the checked string to the employee ("₹1,200 against a limit of ₹2,500").

A. Plain English with the actual values compared, e.g. "₹1,200 against limit ₹2,500 for grade 3". **[Recommended — readable to an employee and consistent with claim_decision.py's display.]**
B. Minimal: just the numbers, e.g. "1200 vs 2500".
C. Other (please describe).

[Answer]:A

---

## Q4 — When FIN-003 refuses, should FIN-008 still be checked (and stored)?

The docstring says refusal order is FIN-008 wins over FIN-003 (a duplicate over-deadline claim is refused as FIN-008). But it doesn't say whether to run FIN-003 first and store both checks, or stop at the first refusal.

One test (`test_a_duplicate_wins_over_the_deadline`) only checks `decided_by == "FIN-008"`, not the number of checks. Another test checks that ALL three rule IDs appear in the checks list for a passing claim.

A. Run all three rules, store all three checks, but set `decided_by` to the first refusal in priority order (FIN-008 > FIN-003 > FIN-001). **[Recommended — gives a complete audit trail and passes all locked tests.]**
B. Stop at the first failing rule, store only the checks run so far.
C. Other (please describe).

[Answer]:A

---

## Assumptions I am making (please correct any that are wrong)

1. `claim["expense_date"]` is always a valid `YYYY-MM-DD` string when it reaches `decide_claim()` — the receipt flow validates it before saving.
2. `claim["amount"]` is always a positive number — receipt flow rejects zero and negative.
3. The `grade` key in `claim` is a string (e.g. `"3"`), and the `meal_limit` dict in `rules` also has string keys — no int/string mismatch needed.
4. `earlier_claims` entries always have `vendor` (str) and `expense_date` (str) keys — from `claims_store.get_claims_for()`.
5. If `grade` is `""` or not in `meal_limit`, the claim goes to `manager_review` (the docstring says this, and `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms it).

These assumptions look correct. Please proceed with them.