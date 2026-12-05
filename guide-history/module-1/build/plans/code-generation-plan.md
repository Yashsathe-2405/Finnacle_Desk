# Code Generation Plan — Module 1: `call_gemini()`

One file changes: `gemini_client.py`. Only the body of `call_gemini()` is written;
everything above it stays exactly as given.

## Steps

- [ ] **Step 1 — Start the timer**
  Call `time.time()` and store the result in `start`. This goes as the very first line
  inside `call_gemini()`, so the duration includes any retries.

- [ ] **Step 2 — Define the inner helper `_call()`**
  Inside `call_gemini()`, define a nested function `_call()` that:
  - Creates `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
  - Calls `client.models.generate_content(model=MODEL_NAME, contents=message_text,
    config=types.GenerateContentConfig(system_instruction=system_instruction))`.
  - Returns the response object.

- [ ] **Step 3 — Apply the tenacity retry to `_call`**
  Decorate `_call` with:
  ```python
  @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
  ```
  This makes tenacity retry `_call` up to 3 attempts total (1 original + 2 retries),
  waiting 1 s, then up to 4 s between attempts.

- [ ] **Step 4 — Call `_call()`, catching final failure**
  After defining `_call`, call it inside a `try/except`:
  - On success, store the response.
  - If tenacity exhausts all attempts it raises `tenacity.RetryError`; catch that (and
    any other `Exception` that leaks out) and raise `GeminiAPIError("Gemini unavailable after 3 attempts")`.

- [ ] **Step 5 — Stop the timer**
  After the successful call, compute `duration = time.time() - start`.

- [ ] **Step 6 — Build and return the dict**
  ```python
  return {
      "reply": response.text or "",
      "usage_metadata": {
          "input_tokens":  response.usage_metadata.prompt_token_count,
          "output_tokens": response.usage_metadata.candidates_token_count,
          "total_tokens":  response.usage_metadata.total_token_count,
      },
      "duration": duration,
  }
  ```

- [ ] **Step 7 — Run the tests**
  `uv run pytest tests/test_module1.py` — all non-live tests must pass.

- [ ] **Step 8 — Run `uv run check.py`**
  Every line must print PASS.
