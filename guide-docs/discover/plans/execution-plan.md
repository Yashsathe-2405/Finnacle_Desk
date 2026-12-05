# Execution Plan — Module 2: RAG over the handbook

## Files that change

| File | What changes |
|---|---|
| `build_index.py` | Fill `split_into_rules()` — the only stub in this file |
| `handbook_search.py` | Fill `search()` and `found_rule_ids()` — the two stubs in this file |

No other file changes. `handler.py`, `main.py`, `gemini_client.py`, and all given helpers stay exactly as they are.

---

## Work, in order

### Unit 1 — `split_into_rules(text)` in `build_index.py`

1. Use `re.finditer(RULE_ID_PATTERN, text)` to find every heading match in order.
2. For each match, `rule_id = match.group(1)`, `title = match.group(2)`.
3. The rule's text starts at `match.end()` (right after the heading) and ends at the start of the next match (or the end of the whole text for the last rule). Strip whitespace.
4. Build `full_content = f"{rule_id} {title}\n\n{text}"`.
5. Return the list of dicts in handbook order.

Why this works: `RULE_ID_PATTERN` is already `re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*', re.MULTILINE)`, so each match is exactly one rule heading. Slicing between consecutive match endpoints ensures no rule swallows the next one.

### Unit 2 — `search(question)` in `handbook_search.py`

1. Call `embed_question(question)` to get the query vector.
2. Call `open_collection()` to get the Chroma collection.
3. Call `collection.query(query_embeddings=[vector], n_results=TOP_K, include=["metadatas", "distances"])`.
4. Chroma returns a list-of-lists for distances and metadatas (one inner list per query). Unpack the first inner list.
5. For each `(metadata, distance)` pair, build a dict:
   - `rule_id`, `title`, `text`, `source` — read from metadata
   - `score = max(0.0, 1.0 - distance)` — clamped to [0, 1]
6. Return the list sorted best-first by score (Chroma already returns them in distance order, so reversing is enough, but sort explicitly for safety).

Why `n_results=TOP_K`: if the collection has fewer entries than TOP_K, Chroma returns however many it has — this is the behaviour the test relies on.

### Unit 3 — `found_rule_ids(reply, passages)` in `handbook_search.py`

1. Build a set of the rule IDs the search found: `found = {p["rule_id"] for p in passages}`.
2. Use `RULE_ID.findall(reply)` to get every rule ID mentioned in the reply, in order.
3. Walk the list; for each ID that is in `found` and not yet seen, add it to the result. Skip duplicates and IDs not in `found`.
4. Return the result list.

No AI call, no imports needed beyond what is already in the file.

---

## Tests

- `uv run pytest tests/test_module2.py` — the five non-live tests cover all three functions. The live test is skipped automatically unless `RUN_LIVE=1` is set.
- After the index is built: `uv run build_index.py` must end with "Rules indexed: 12".
- End-to-end: `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001.
- Hallucination guard: `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no FIN-099 citation.
- `uv run check.py` must pass every line.

---

## What is not in this plan

- No new dependencies.
- No changes to the prompt or the system instruction.
- No extra test file (the locked tests are sufficient; one could be added later if a gap appears).
