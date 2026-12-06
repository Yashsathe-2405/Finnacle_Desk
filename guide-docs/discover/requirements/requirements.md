# Requirements — Module 3b: the guard and the agent

## Goal
Give FinnacleDesk an agent loop: the AI model decides which MCP tool to call, the desk calls it,
and the model answers from what the tool returned. Two hard guardrails are enforced in code, not
in a prompt, because a prompt can be talked out of a rule and code cannot.

---

## Functional requirements

### FR-1 — Guard: refuse another employee's ID
`guard.refusal_for(text, asker_id)` must scan the message for any token matching
`\b[Ee]\d{3}\b`. If a match is found that is not the asker's own ID (case-insensitive
comparison), it returns `{"title": "Access not permitted", "reason": "You can only view
your own claims. Please ask the Finance team for help."}`.
If the message contains no such token, or only the asker's own ID, it returns `None`.

**Test:** `test_the_guard_refuses_another_employees_id` and
`test_the_guard_lets_through_no_id_or_the_askers_own`.

### FR-2 — Guard runs before any AI call
`handler.py` (given) calls `guard.refusal_for()` before `agent.answer()`. When the guard
returns a refusal, the handler returns immediately; `agent.answer()` is never called.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` — `model.calls == 0`
and `steps == [{"kind": "refusal", ...}]`.

### FR-3 — Agent: model–tool loop via LangGraph StateGraph
`agent.answer(session, text, asker_id)` builds and runs a `StateGraph` with two nodes and
one conditional edge:

- **model node** — calls `call_model(contents, tools)`, appends its reply to the conversation,
  increments the AI-call counter, and records an `ai_step()`.
- **tool node** — for each tool call the model requested: calls `call_tool()`, records a
  `tool_step()`, and appends a `tool_reply()` message to the conversation.
- **routing edge** (after the model node) — if the last model reply has tool calls *and*
  `ai_calls < MAX_AI_CALLS`, route to the tool node; otherwise route to `END`. State is
  never changed inside this edge.

**Test:** `test_the_agent_calls_the_tool_then_answers`, `test_the_steps_are_in_the_order_they_happened`.

### FR-4 — Hard stop at 4 AI calls
`MAX_AI_CALLS = 4` is defined in `agent.py`. The routing edge enforces it: once 4 AI calls
have been made, the loop ends regardless of whether the model is still requesting tools.

**Test:** `test_the_agent_stops_after_four_ai_calls` — `model.calls <= 4`.

### FR-5 — Return shape
`agent.answer()` returns a dict with:
`reply`, `steps` (in order: each ai_step then each tool_step as they happened),
`ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.
All token counts are summed across AI calls.

**Test:** `test_the_tokens_are_added_up`, `test_two_messages_in_a_row_through_the_chat_page`.

---

## Guardrails (what must never happen)

| What must never happen | How code enforces it |
|---|---|
| A message about another employee's claims reaches the AI model | `guard.refusal_for()` returns before `agent.answer()` is called |
| The agent loops indefinitely | `MAX_AI_CALLS = 4` checked in the routing edge, not in a prompt |

---

## Scope
Only `guard.py` and `agent.py` change. `handler.py`, `model_tools.py`, `mcp_runtime.py`, and
`tests/test_module3b.py` are not touched. No conversation memory, no user questions back, no
allow-list (those are in the full build).
