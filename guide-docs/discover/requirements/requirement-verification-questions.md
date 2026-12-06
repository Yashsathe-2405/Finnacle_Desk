# Requirements Questions — Module 3b

Before I write the requirements I want to confirm two things. The task description and the tests
answer most questions clearly; these are the two spots where the answer changes what I build.

---

## Q1 — Staff ID pattern in the guard

The task says IDs look like `E012` or `e012`. The test passes messages like `"What did E013 claim?"`.

Should the guard match **only** the pattern `E` (or `e`) followed by exactly three digits — that is,
the regex `\b[Ee]\d{3}\b` — or should it match any run of digits after E (for example `E1234` or `E9`)?

- **A. Exactly one letter `E` (or `e`) followed by exactly three digits** ← my recommendation.
  Every staff ID in the CSV is in that format (E012, E017, …), and the tests only use that format.
- B. One letter `E` (or `e`) followed by one or more digits (looser match).
- C. Any uppercase letter followed by digits (broader, would catch codes like `FIN-001`).
- D. Other (please describe).

[Answer]:A

---

## Q2 — What the refusal message should say

The guard must return `{"title": "...", "reason": "..."}` in plain words for the employee.
I'll write something like:

- title: `"Access not permitted"`
- reason: `"You can only view your own claims. Please ask the Finance team for help."`

Is that tone and wording acceptable, or would you like different wording?

- **A. That wording is fine** ← my recommendation.
- B. Different title (please describe).
- C. Different reason (please describe).
- D. Other (please describe).

[Answer]:A

---

## Assumptions I am making

These follow directly from the task and the tests; I'm listing them so you can correct any that
are wrong before I build.

1. **The agent uses `langgraph.graph.StateGraph`** with `TypedDict` state. The state holds the
   conversation contents, the tool list, the reply, the step log, usage counters, tool results,
   and the AI-call counter. All of that is set inside the two nodes, never inside the edge.

2. **The routing edge** checks two things: did the model ask for tools AND is the AI-call count
   below `MAX_AI_CALLS` (4)? If both are true → go to the tool step. Otherwise → `END`.

3. **`list_tools` is called once** at the start of `answer()`, before the graph is built, and the
   result is closed over by the nodes. This is simpler than storing the tool list in state.

4. **The tool step calls every tool the model requested in the same turn**, one after another,
   collects their results, then uses `tool_reply()` to build the next message for the model.

5. **`call_model` and `call_tool` are called with `await`** because they are async, and the
   `StateGraph` nodes are `async def` functions.

6. **The guard's regex is case-insensitive on the letter E** but the digits must be exactly three.
   The check compares every match against the asker's own ID (also upper-cased for the comparison).

7. **No conversation memory** — each call to `answer()` starts fresh with only the user's message,
   as the task rules say.


Ans: Your assumptions look correct. Please proceed with this approach.