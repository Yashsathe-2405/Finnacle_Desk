# Requirement Verification Questions — Module 2

These questions cover the only decisions where your answer would change what I build.
My recommended option is marked for each one.

---

**Q1 — Score when Chroma returns a distance > 1**

Chroma's cosine distance is normally between 0 and 1, but it can slightly exceed 1 due
to floating-point rounding. The rule says "kept between 0 and 1". Should I clamp the
score with `max(0.0, 1.0 - distance)`?

- A. Yes — clamp to [0, 1] using `max(0.0, 1.0 - distance)`. ← **recommended**
- B. No — trust Chroma to stay in range and don't clamp.
- C. Raise an error if the distance is out of range.
- D. Other (please describe).

[Answer]: A

---

**Q2 — What to do when the index is missing at search time**

`open_collection()` raises `FileNotFoundError` if `chroma_data/` doesn't exist.
If `search()` is called before `build_index.py` has been run, should it let that error
bubble up, or catch it and return an empty list?

- A. Let the `FileNotFoundError` bubble up — `handler.py` already catches it. ← **recommended**
- B. Catch it in `search()` and return `[]`.
- C. Other (please describe).

[Answer]: A

---

**Q3 — Order in `found_rule_ids()` when the same ID appears more than once in the reply**

The docstring says "in the order the reply first names them". If the reply says
"FIN-001 … FIN-001 … FIN-003", should FIN-001 appear once (at its first position) or twice?

- A. Once — deduplicate, keeping the first occurrence. ← **recommended**
- B. Twice — include every occurrence.
- C. Other (please describe).

[Answer]: A

---

**Q4 — How many results `search()` returns when fewer than TOP_K passages are in the index**

The test uses a fake index with 4 rules and TOP_K is 5. Should `search()` return however
many exist (up to TOP_K), or always exactly TOP_K?

- A. Return however many exist — `min(TOP_K, collection size)`. ← **recommended**
- B. Pad with empty entries to always return exactly TOP_K.
- C. Other (please describe).

[Answer]: A

---

**Q5 — Passage `source` field**

`handler.py` reads `passage["source"]` and passes it into the response. The metadata
stored by `build_index.py` already includes `"source": "FinWorks Finance Policy"`.
Should `search()` read that value from the metadata, or hard-code it?

- A. Read it from the metadata — `metadata["source"]`. ← **recommended**
- B. Hard-code `"FinWorks Finance Policy"` in `search()`.
- C. Other (please describe).

[Answer]: A
