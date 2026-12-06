"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _norm(vendor: str) -> str:
    """Lowercase, leading/trailing spaces stripped, internal runs of whitespace collapsed to one space."""
    return re.sub(r"\s+", " ", (vendor or "").strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2 — build the duplicate-lookup set once from earlier_claims
    seen: set[tuple[str, date]] = {
        (_norm(c["vendor"]), date.fromisoformat(c["expense_date"]))
        for c in earlier_claims
    }

    # Step 3 — FIN-001: meal limit by grade
    limit = rules["meal_limit"].get(claim["grade"])
    if limit is None:
        fin001_passed = False
        fin001_checked = f"grade {claim['grade']!r} is not on the rule card"
    else:
        fin001_passed = float(claim["amount"]) <= limit
        fin001_checked = (
            f"\u20b9{float(claim['amount']):,.2f}".rstrip("0").rstrip(".")
            + f" against limit \u20b9{limit:,.0f} for grade {claim['grade']}"
        )
    fin001: dict = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed,
    }

    # Step 4 — FIN-003: 30-day deadline
    expense_date = date.fromisoformat(claim["expense_date"])
    age = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age <= max_age
    fin003: dict = {
        "rule_id": "FIN-003",
        "name": "Submitted within 30 days",
        "checked": (
            f"{claim['expense_date']} is {age} day{'s' if age != 1 else ''} "
            f"before {today.isoformat()}, limit {max_age} days"
        ),
        "passed": fin003_passed,
    }

    # Step 5 — FIN-008: duplicate check (single set lookup)
    claim_key = (_norm(claim["vendor"]), expense_date)
    fin008_passed = claim_key not in seen
    fin008: dict = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"{claim_key[0]} on {claim['expense_date']}",
        "passed": fin008_passed,
    }

    # Step 6 — priority: FIN-008 > FIN-003 > FIN-001 > all-pass
    if not fin008_passed:
        decision, decided_by = "refused", "FIN-008"
    elif not fin003_passed:
        decision, decided_by = "refused", "FIN-003"
    elif not fin001_passed:
        decision, decided_by = "manager_review", ""
    else:
        decision, decided_by = "approved", "AUTO-001"

    # Step 7 — return; checks always in FIN-001, FIN-003, FIN-008 order
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": [fin001, fin003, fin008],
    }
