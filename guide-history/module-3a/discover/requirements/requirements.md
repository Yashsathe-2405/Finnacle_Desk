# Requirements — Module 3a: `get_my_expense_claims`

## Goal

Add one MCP tool, `get_my_expense_claims`, to `finnacle_mcp_server/server.py`. It gives an employee a JSON list of their own expense claims, newest first. No employee may ever see another employee's claims, regardless of how the question is worded, because the tool never accepts an employee identifier as input.

---

## Functional requirements

**FR-1 Identity from the system, never from the model.**
The tool reads who is asking from `ctx.request_context.meta` using `getattr(..., "asker_id", None)`. The desk puts this value there; the AI model never touches it.

**FR-2 No inputs.**
The tool accepts no arguments whatsoever. A Pydantic model with no fields enforces this, so the AI model has no field it could use to name a different employee. The tool's `inputSchema` will have no `properties`.

**FR-3 Reject calls with no asker.**
If `asker_id` is `None` (the caller sent no `_meta`), the tool raises a `ValueError` whose message contains the word "asker". The MCP framework turns this into an error result.

**FR-4 Return own claims only, newest first.**
The tool filters `data/expense_claims.csv` to rows where `employee_id` matches the asker, sorts them by `submitted_on` descending, and returns them as a JSON string. An unknown employee ID returns an empty JSON list `[]`, not an error.

**FR-5 Field format.**
Each claim object in the JSON list includes all eight CSV fields: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD), `vendor`, `category`, `amount` (in rupees, as a number), `status`, and `submitted_on` (YYYY-MM-DD).

**FR-6 Description written for the AI model.**
The tool's docstring describes what it returns, every field and its format, and states that it takes no input. This is what the model reads when it decides whether to call the tool.

**FR-7 Log to stderr only.**
All logging uses `logger` (Python's `logging` module). `print()` is never called; a stray `print` to stdout would corrupt the MCP stdio connection.

---

## Guardrails (what must never happen, and how code enforces it)

| What must never happen | How the code prevents it |
|---|---|
| Employee A sees Employee B's claims | Tool has no input fields; identity comes only from `_meta` set by the desk |
| A call with no identity succeeds | `getattr` returns `None` → `ValueError` raised before any data is read |
| The model supplies an employee ID | No `employee_id` parameter exists in the tool signature or input model |
| Logging leaks to stdout | Only `logger.*` calls; no `print()` |

---

## How each requirement is tested

| Requirement | Test in `test_module3a.py` |
|---|---|
| FR-1, FR-4 | `test_an_employee_sees_only_their_own_claims` — E017 gets only EXP-0033 |
| FR-2 | `test_the_tool_takes_no_inputs` — asserts `inputSchema` has no `properties` |
| FR-3 | `test_a_call_with_no_asker_is_refused` — asserts `isError` and "asker" in message |
| FR-4 (order) | `test_claims_come_newest_first` — E012 gets `["EXP-0031", "EXP-0027"]` |
| FR-4 (unknown) | `test_an_unknown_employee_gets_no_claims` — E999 gets `[]` |
| FR-5 | `test_each_claim_has_the_described_fields` — checks all eight fields and date format |
| tool exists | `test_the_tool_exists` — lists tools and asserts `get_my_expense_claims` is present |
