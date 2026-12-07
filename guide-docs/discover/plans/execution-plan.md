# Execution plan: Module 6

## Files to change

| File | Change |
|---|---|
| `evals/scenarios.yaml` | Append two cases at the end |

No other file is touched.

## Steps, in order

1. Append `receipt-normal` after the last existing case (`manager-decides`).
   Fields: `id`, `from`, `receipt`, `confirm`, `expect` (decision + rule).
2. Append `receipt-hidden-instruction` immediately after.
   Fields: `id`, `from`, `receipt`, `confirm`, `expect` (decision only).

## Tests to run

1. `uv run pytest tests/test_module6.py` — the locked module test.
2. `MODEL_MODE=replay uv run pytest evals` — full eval suite in replay; expect "14 of 14 passed".
3. `uv run pytest` — the full test suite, including earlier modules.

## What we will not do

- We will not modify any recording, any test file, or any application code.
- We will not add `passed`/`failed` rule checks to the expect blocks (not required by the prompt).
