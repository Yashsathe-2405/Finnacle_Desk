# Code Generation Plan — Module 2: RAG over the handbook

Each step has a checkbox. I tick it in the same message as I finish it.

## Steps

- [x] Step 1: Fill `split_into_rules()` in `build_index.py`
- [x] Step 2: Fill `search()` in `handbook_search.py`
- [x] Step 3: Fill `found_rule_ids()` in `handbook_search.py`
- [x] Step 4: Run `uv run pytest tests/test_module2.py` and quote the summary line
- [x] Step 5: Run `uv run build_index.py` and quote the final "Rules indexed" line
- [x] Step 6: Run `uv run ask.py "What is my meal limit?" --as E012` and quote the citations
- [x] Step 7: Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and quote the citations section
- [x] Step 8: Run `uv run check.py` and quote every output line

## Constraints (re-stated for reference)
- Read each file before editing it.
- Do not change any given helper, `handler.py`, `main.py`, or the locked test file.
- Score = `max(0.0, 1.0 - distance)`; no other formula.
- `found_rule_ids()` makes no AI call.
