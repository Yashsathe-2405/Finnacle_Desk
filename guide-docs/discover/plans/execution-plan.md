# Execution Plan — Module 3a: `get_my_expense_claims`

## Files changed

| File | Action |
|---|---|
| `finnacle_mcp_server/server.py` | Add the `get_my_expense_claims` tool below the existing comment marker |

That is the only application file that changes.

## Files left untouched

- `mcp_runtime.py` — already passes `asker_id` in `_meta` correctly
- `tests/test_module3a.py` — locked; not changed
- `data/expense_claims.csv` — read-only data
- Every other existing file

## What I will add to `server.py`

One Pydantic model with no fields (enforces zero inputs), and one tool function. In order:

1. `class GetMyExpenseClaimsInput(BaseModel): pass`
   — An empty model. FastMCP reads this as the input schema and exposes `{"type": "object", "properties": {}}` to the AI model, which is what `test_the_tool_takes_no_inputs` checks.

2. `@mcp.tool() def get_my_expense_claims(ctx: Context) -> str:`
   - Read `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`.
   - If `None`, raise `ValueError("No asker_id in request meta — cannot identify who is asking.")`.
   - Load `data/expense_claims.csv` using a path relative to `server.py` (`Path(__file__).parent.parent / "data" / "expense_claims.csv"`).
   - Filter rows where `employee_id == asker_id`, sort by `submitted_on` descending, return as `json.dumps(list_of_dicts)`.
   - Log at INFO level using `logger`; no `print()` calls.

## Tests to run after the code is written

```
uv run pytest tests/test_module3a.py
uv run tools_check.py --as E017
uv run tools_check.py --as E012
uv run check.py
```

## What I will not do

- I will not add pagination, caching, or any filtering by date range or status — that is out of scope.
- I will not add a user-stories document — the prompt does not ask for one.
