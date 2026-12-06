# Code Generation Plan — Module 3a: `get_my_expense_claims`

## File: `finnacle_mcp_server/server.py`

- [ ] **Step 1 — Add the import for `Path` and `csv`**
  Add `import csv` and `from pathlib import Path` to the imports block at the top of the file.
  (`json` and `logging` are already imported; `Path` and `csv` are not.)

- [ ] **Step 2 — Add the empty input model**
  After the `SearchHandbookInput` class, add:
  ```python
  class GetMyExpenseClaimsInput(BaseModel):
      """Accepts no fields: the model has no way to name an employee."""
  ```
  This gives FastMCP an explicit empty schema to publish.

- [ ] **Step 3 — Add the tool function**
  Below the `# Module 3a:` comment marker, add `@mcp.tool()` and
  `def get_my_expense_claims(ctx: Context) -> str:` with:

  - A docstring (the AI model's description) covering:
    - what the tool does and that it takes no input
    - each field: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD),
      `vendor`, `category`, `amount` (rupees, numeric), `status`, `submitted_on` (YYYY-MM-DD)
    - that results are sorted newest `submitted_on` first

  - Read `asker_id = asker_id_from(ctx)` (the helper already in the file).

  - If `asker_id is None`, raise `ValueError("No asker_id in request meta — cannot identify who is asking.")`.

  - Build the CSV path:
    `DATA = Path(__file__).parent.parent / "data" / "expense_claims.csv"`

  - Open the CSV with `csv.DictReader`, filter rows where `row["employee_id"] == asker_id`,
    collect into a list.

  - Sort the list by `row["submitted_on"]` descending (string ISO-date sort works correctly).

  - Log at INFO: `logger.info("get_my_expense_claims called by %s, returning %d claims", asker_id, len(claims))`

  - Return `json.dumps(claims, ensure_ascii=False)`.

- [ ] **Step 4 — Verify no `print()` calls were added**
  Read the diff and confirm only `logger.*` is used for output.

## Tests to run (in order)

- [ ] **Step 5** — `uv run pytest tests/test_module3a.py` — all 6 pass
- [ ] **Step 6** — `uv run tools_check.py --as E017` — shows EXP-0033 only
- [ ] **Step 7** — `uv run tools_check.py --as E012` — shows EXP-0031 and EXP-0027 only
- [ ] **Step 8** — `uv run check.py` — every line PASS
