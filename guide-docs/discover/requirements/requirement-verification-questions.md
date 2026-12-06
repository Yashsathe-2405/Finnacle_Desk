# Requirement Verification Questions — Module 3a

**One question below needs your answer before I write the requirements. The others I have answered myself from reading the code and the prompt; my answers are shown so you can correct them if needed.**

---

## Q1 — Sort order: what field determines "newest first"? *(needs your answer)*

The CSV has two date-like fields: `expense_date` (the day the expense happened) and `submitted_on` (the day the employee filed the claim). Both are plausible "newest". From the test:

- E012's claims must come out `["EXP-0031", "EXP-0027"]`.
- EXP-0031 has `submitted_on = 2026-12-02` and EXP-0027 has `submitted_on = 2026-11-21`.
- EXP-0031 has `expense_date = 2026-12-02` and EXP-0027 has `expense_date = 2026-11-20`.

Both fields give the same order for E012, so the test doesn't tell us which one. For consistency with how finance teams think ("when was this filed?"), `submitted_on` feels more natural, but I want to confirm.

Options:
- **A** Sort by `submitted_on` descending *(my assumption)*
- **B** Sort by `expense_date` descending
- **C** Sort by `claim_id` descending (lexicographic, e.g. EXP-0033 > EXP-0027)
- **D** Other (please describe)

**Recommended: A** — `submitted_on` is "when it entered the system", which is the most useful ordering for someone checking their claim status.

[Answer]:A

---

## Assumptions I am making (please correct any that are wrong)

1. **The tool reads `data/expense_claims.csv` relative to the project root.** I will use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` so the path works from any working directory.

2. **A completely unknown employee ID (e.g. E999) returns an empty list, not an error.** The test `test_an_unknown_employee_gets_no_claims` confirms this.

3. **The tool returns a JSON string** (like `search_handbook` does), not a Python list. `call_tool` in `mcp_runtime.py` does `json.loads(text)`, so the tool must return a string.

4. **The "no inputs" Pydantic model** will be `class GetMyExpenseClaimsInput(BaseModel): pass` — a model with no fields. FastMCP will expose an empty `inputSchema` with no `properties`, which is what the test checks.

5. **All logging goes through `logger` (Python's `logging` module), never `print`.** The existing server already sets up `logger = logging.getLogger(__name__)`.

6. **I will not change `mcp_runtime.py`, `tests/test_module3a.py`, or any other given file.**

Your assumptions are correct.
Please proceed with these assumptions, implement only the missing functionality, and keep the existing architecture and tests unchanged.