# Module 4 Requirements: decide_claim()

**Goal:** Fill in `decide_claim()` in `claim_rules.py` so the desk can decide expense claims with three policy rules, entirely in code — with no AI call, no files, and no database inside the function. This is the safety guarantee: code that works from the facts it is given cannot be talked into a different answer by text printed on a receipt.

---

## Functional requirements

### FR-1 — FIN-001 meal limit by grade
The function checks the claim amount against the meal limit for the employee's grade (from `rules["meal_limit"]`). Amount ≤ limit passes (`passed: True`). Amount > limit fails (`passed: False`) and the final decision is `manager_review`. If the grade is unknown (empty string or not a key in `meal_limit`), the check fails and the decision is `manager_review`.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR-2 — FIN-003 deadline
The function checks that the expense date is at most `rules["max_age_days"]` days before `today` (both compared as `datetime.date`). Exactly 30 days old passes; 31 days old is refused with `decided_by = "FIN-003"`.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR-3 — FIN-008 duplicate detection
Before checking any claim, the function builds a set of `(normalised_vendor, expense_date)` pairs from `earlier_claims` once — where normalised means lower-case with leading, trailing, and internal extra spaces removed. If the new claim's normalised vendor and date match any pair in the set, the claim is refused with `decided_by = "FIN-008"`. Each duplicate lookup is a single set membership test.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`.

### FR-4 — Decision priority and result shape
All three checks always run and are stored (complete audit trail). The final decision follows this priority:
- If FIN-008 fails → `"refused"`, `decided_by = "FIN-008"`.
- Else if FIN-003 fails → `"refused"`, `decided_by = "FIN-003"`.
- Else if FIN-001 fails → `"manager_review"`, `decided_by = ""`.
- Else all pass → `"approved"`, `decided_by = "AUTO-001"`.

The return value is `{"decision": ..., "decided_by": ..., "checks": [...]}`. Each check has `rule_id`, `name`, `checked` (a plain-English string with the actual values), and `passed` (bool).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`.

---

## Guardrails (what must never happen)

| What must never happen | How code enforces it |
|---|---|
| A claim over the meal limit is approved | FIN-001 fail → `manager_review`, never `approved` |
| A claim for an unknown grade is approved | Grade not in `meal_limit` → `manager_review` |
| A duplicate claim is approved or sent for review | FIN-008 fail → `"refused"`, highest priority |
| An expired claim is filed silently | FIN-003 fail → `"refused"` |
| The AI influences the financial decision | `decide_claim()` is pure Python; no model call inside it |

---

## What is not in scope
- `claim_decision.py` AUTO-001 guardrails (meal category, receipt text, ₹2,000 auto-limit) — already in the given file.
- Any changes to the given files or the locked test file.
