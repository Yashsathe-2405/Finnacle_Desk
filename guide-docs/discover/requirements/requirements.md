# Requirements — Module 2: RAG over the handbook

## Goal

The desk must answer Finance questions from the company handbook, not from Gemini's memory. It finds the handbook rules whose meaning is closest to the question, gives those rules to Gemini, and shows as sources only the rules the search actually returned. A rule ID Gemini invents is never shown as a source.

---

## Functional requirements

### FR-1 Split the handbook into rules
`split_into_rules(text)` in `build_index.py` splits the cleaned handbook text into exactly one dict per rule. Each dict has:
- `rule_id` — the ID from the heading (e.g. `"FIN-001"`),
- `title` — the rule name from the heading (e.g. `"Meals"`),
- `text` — everything from the end of the heading line to the start of the next heading, whitespace trimmed,
- `full_content` — `f"{rule_id} {title}\n\n{text}"` — the string that gets embedded.

A rule's text must stop at the next heading so no rule swallows the next one. Rules are returned in handbook order.

**How it is tested:** `test_the_handbook_splits_into_its_12_rules` checks there are exactly 12 rules, all with valid IDs. `test_each_rule_has_its_id_title_and_text` checks FIN-001's title, that its text contains "2,500", that it does not contain "FIN-003", and that `full_content` starts with `"FIN-001 Meals"`.

---

### FR-2 Search for closest passages
`search(question)` in `handbook_search.py` returns a list of up to `TOP_K` passage dicts, best first. Each dict has: `rule_id`, `title`, `text`, `source` (all from Chroma metadata), and `score` (a float from 0 to 1). The score is `max(0.0, 1.0 - distance)`, where `distance` is the cosine distance Chroma returns. If the index has fewer than `TOP_K` passages, however many exist are returned.

The function calls the given `embed_question()` to turn the question into a vector, then calls `open_collection().query()` to get the nearest passages.

**How it is tested:** `test_the_closest_rule_comes_first` verifies the best-matching passage is first with a score > 0.99. `test_passages_are_best_first_with_all_their_fields` verifies scores are descending, all in [0, 1], all required fields are present, and length ≤ TOP_K.

---

### FR-3 Return only rule IDs the search found
`found_rule_ids(reply, passages)` in `handbook_search.py` scans `reply` for rule IDs (using the `RULE_ID` pattern already in the file), then returns only those IDs that appear in `passages`, in the order they first appear in the reply. Each ID appears at most once. No AI call is made.

**Guardrail:** A rule ID Gemini invents (e.g. `FIN-099`) is never in the list, because it will not be in `passages`.

**How it is tested:** `test_only_rule_ids_the_search_found_are_kept` passes a reply mentioning FIN-099 and FIN-001 and passages containing only FIN-001 and FIN-003 — expects `["FIN-001"]`. `test_a_made_up_rule_is_never_shown_as_a_source` runs through the full handler with a mocked reply that names FIN-099, and checks citations contain only FIN-001.

---

## Guardrails (what must never happen and how code prevents it)

| Must never happen | How code prevents it |
|---|---|
| A made-up rule ID (e.g. FIN-099) appears as a source | `found_rule_ids()` checks every matched ID against the `passages` list before returning it |
| One rule's text includes the next rule's content | `split_into_rules()` ends each rule's text at the start of the next heading match |
| A score outside [0, 1] | `search()` clamps with `max(0.0, 1.0 - distance)` |
| An AI call inside `found_rule_ids()` | The function uses only `re.findall` and a set lookup — no `genai` call |

---

## What is not in scope

No changes to `handler.py`, `main.py`, `gemini_client.py`, `open_collection()`, `embed_question()`, `download_handbook()`, `embed_passages()`, `build_index()`, or `tests/test_module2.py`.
