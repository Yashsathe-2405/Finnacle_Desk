# Execution Plan — Module 1: `call_gemini()`

## Files changed
| File | Change |
|------|--------|
| `gemini_client.py` | Fill the body of `call_gemini()` only. Everything above the function stays exactly as given. |

No other file changes. `main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, and `pyproject.toml` are untouched.

## Work, in order

1. **Write the inner helper** `_call()` inside `call_gemini()`.
   - Creates `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
   - Calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
   - Returns the response object.

2. **Wrap `_call` with tenacity** using `retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=False)`.
   On final failure, catch the tenacity `RetryError` and raise `GeminiAPIError` with a short message.

3. **Time the call** with `time.time()` before and after, so `duration` includes any retries.

4. **Extract the return dict** from the response:
   - `reply`: `response.text or ""`
   - `usage_metadata`: read `prompt_token_count`, `candidates_token_count`, `total_token_count` directly from `response.usage_metadata`.
   - `duration`: elapsed seconds as a float.

## Tests
- Run `uv run pytest tests/test_module1.py` (6 tests; the `live` test is skipped without `RUN_LIVE=1`).
- All 6 non-live tests must pass.

## What this plan does not do
- Does not add conversation history (Module 3).
- Does not add image support (later module).
- Does not change `pyproject.toml` or any pinned version.
