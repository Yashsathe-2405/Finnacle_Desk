# Requirement Verification Questions — Module 1

Before writing the requirements document, I need your answers to these questions.
Mark your choice by replacing `[ ]` with `[x]`, or write in the "Other" field.

---

**Q1 — What should `call_gemini()` return when Gemini's response has no text?**

The docstring says `reply` should be `""` when there is no text. The tests only
check the happy-path text. I want to confirm the empty-string default is correct.

- [x] A. Return `""` for `reply` (matches the docstring). ← **My recommendation** — it keeps the caller from crashing on `None`.
- [ ] B. Raise a `GeminiAPIError` even though the HTTP call succeeded.
- [ ] C. Return `"(no reply)"` as a placeholder string.
- [ ] D. Other (please describe):

[Answer]:A

---

**Q2 — Should the retry kick in for every exception, or only for network / server errors?**

Tenacity can retry on `Exception` (retries everything) or on a narrower set.
The tests inject a plain `RuntimeError`, so the retry must catch at least that.

- [x] A. Retry on any `Exception` — simple, and the tests use `RuntimeError`. ← **My recommendation** — matches the test fixture exactly.
- [ ] B. Retry only on specific error types (e.g., HTTP 429 / 503 from the SDK).
- [ ] C. Other (please describe):

[Answer]:A

---

**Q3 — My assumptions — please correct me if any are wrong**

I am not asking you to choose; just let me know if anything below is incorrect.

1. `MODEL_NAME = "gemini-3.5-flash-lite"` stays as written — I will not change it even if it looks like a typo compared to Gemini's public model list.
2. The `@traceable` decorator line and everything above `call_gemini()` are untouched.
3. The `tenacity` retry decorator goes *inside* the function body (wrapping a helper), not on top of `call_gemini()` itself — because `@traceable` must be the outermost decorator.
4. `pyproject.toml` versions are not changed unless a package's latest on PyPI is lower than what is pinned.

[Corrections]:Please proceed with these assumptions and avoid unrelated changes.

