# Requirements — Module 1: `call_gemini()`

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that
FinnacleDesk can ask Gemini one question and get back the answer with its real token counts,
retrying automatically when Gemini is busy.

---

## Functional requirements

### FR-1 Call Gemini and return the answer
`call_gemini()` must call the Gemini API using
`genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and
`client.models.generate_content(model=MODEL_NAME, contents=message_text,
config=types.GenerateContentConfig(system_instruction=system_instruction))`.
It must return a dict with:
- `reply`: the response text, or `""` if the response contains no text.
- `usage_metadata`: `{"input_tokens", "output_tokens", "total_tokens"}` read directly from
  `response.usage_metadata.prompt_token_count`, `candidates_token_count`, `total_token_count`.
  These numbers must never be estimated or invented.
- `duration`: a `float` counting the seconds the whole call (including any retries) took.

**Tested by:** `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`,
`test_it_sends_the_question_and_the_instruction`, `test_it_reports_how_long_the_call_took`.

### FR-2 Retry up to 3 attempts on failure
If the Gemini call raises any exception, `call_gemini()` must try again, up to 3 attempts in
total, waiting a little longer between each attempt (tenacity: `stop_after_attempt(3)`,
`wait_exponential(multiplier=1, min=1, max=4)`). The retry wraps a helper inside the
function body so that `@traceable` stays as the single outermost decorator.

**Tested by:** `test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`.

### FR-3 Raise `GeminiAPIError` after all attempts fail
If all 3 attempts raise an exception, `call_gemini()` must raise `GeminiAPIError` with a
short message. `handler.py` catches this and shows the employee a friendly reply.

**Tested by:** `test_it_gives_up_after_three_attempts`.

---

## Guardrails (what must never happen)

| # | Rule | How code enforces it |
|---|------|----------------------|
| G-1 | The API key is never printed, logged, or written to any file. | The key is read only via `os.getenv("GEMINI_API_KEY")`; no logging or file writes touch it. |
| G-2 | Token counts are never made up. | They are read directly from `response.usage_metadata`; there is no fallback arithmetic. |
| G-3 | `@traceable` stays as the outermost decorator. | Retry logic lives inside the function body, not as an additional decorator on `call_gemini()`. |
| G-4 | No file other than `gemini_client.py` is changed (plus any new test file). | Confirmed in checklist and execution plan. |

---

## Scope
One deliverable: the body of `call_gemini()` in `gemini_client.py`. Nothing else changes.
