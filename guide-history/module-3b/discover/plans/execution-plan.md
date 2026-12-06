# Execution Plan — Module 3b: the guard and the agent

## Files that change

| File | What changes |
|---|---|
| `guard.py` | Fill in `refusal_for()` |
| `agent.py` | Fill in `answer()` |

No other file changes. `handler.py`, `model_tools.py`, `mcp_runtime.py`, and
`tests/test_module3b.py` are not touched.

---

## Unit of work 1 — `guard.refusal_for()`

**What it does:**
Scan `text` for every token matching `\b[Ee]\d{3}\b`. Compare each match
(upper-cased) against `asker_id.upper()`. If any match differs from the asker's own ID,
return `{"title": "Access not permitted", "reason": "You can only view your own claims.
Please ask the Finance team for help."}`. Otherwise return `None`.

**Why regex in code, not a prompt rule:** a prompt can be overridden by a clever message;
a regex cannot. The refusal happens before `agent.answer()` is ever called.

**Tests covered:** `test_the_guard_refuses_another_employees_id`,
`test_the_guard_lets_through_no_id_or_the_askers_own`,
`test_a_refused_message_makes_no_ai_call_and_no_tool_call`.

---

## Unit of work 2 — `agent.answer()`

**What it does:**
Build and run a LangGraph `StateGraph`. The state is a `TypedDict` with:

```
contents       list[types.Content]   the conversation so far
tools          list[dict]            MCP tool descriptors (set once before the graph runs)
reply          str                   the model's last text answer
steps          list[dict]            ai_step / tool_step records in call order
ai_calls       int                   number of AI calls made so far
input_tokens   int                   summed across AI calls
output_tokens  int                   summed across AI calls
total_tokens   int                   summed across AI calls
tool_results   list[dict]            {"name": ..., "data": ...} for every tool call
tool_calls     list                  the FunctionCall objects from the last model reply
```

**Two nodes:**

- `model_node` — awaits `call_model(state["contents"], state["tools"])`, appends the
  returned `content` to `contents`, increments `ai_calls`, accumulates tokens, records
  `ai_step()`, stores the tool calls list and the reply text. Returns updated state.

- `tool_node` — iterates `state["tool_calls"]`. For each call, awaits
  `call_tool(session, name, args, asker_id)`, records a `tool_step()`, appends to
  `tool_results`. After all calls, appends `tool_reply(calls_and_results)` to `contents`.
  Returns updated state.

**One conditional edge** (after `model_node`):
If `state["tool_calls"]` is non-empty *and* `state["ai_calls"] < MAX_AI_CALLS` → `"tool_node"`.
Otherwise → `END`. **No state changes inside this function.**

**Entry point:** `model_node`. Initial state seeds `contents` with the user message and
`tools` with the result of `await list_tools(session)` (called once before `graph.compile()`).

**Graph is compiled and run with `await graph.ainvoke(initial_state)`.**

**Tests covered:** `test_the_agent_calls_the_tool_then_answers`,
`test_the_steps_are_in_the_order_they_happened`, `test_the_tokens_are_added_up`,
`test_the_agent_stops_after_four_ai_calls`,
`test_two_messages_in_a_row_through_the_chat_page`.

---

## What is not built

- Conversation memory (the full build only).
- Questions back to the user (the full build only).
- A YAML allow-list (the full build only).
