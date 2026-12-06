# Code Generation Plan — Module 3b: the guard and the agent

## `guard.py`

- [ ] **Step 1** — Import `re` at the top of the file.
- [ ] **Step 2** — Compile the pattern `re.compile(r"\b[Ee]\d{3}\b")` as a module-level constant `_STAFF_ID`.
- [ ] **Step 3** — In `refusal_for()`, find all matches with `_STAFF_ID.findall(text)`.
- [ ] **Step 4** — For each match, compare `match.upper()` against `asker_id.upper()`. If any differs, return `{"title": "Access not permitted", "reason": "You can only view your own claims. Please ask the Finance team for help."}`.
- [ ] **Step 5** — If no foreign ID was found, return `None`.

## `agent.py`

- [ ] **Step 6** — Add imports: `TypedDict` from `typing`, `StateGraph` and `END` from `langgraph.graph`, and the helpers (`list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`) from `model_tools`.
- [ ] **Step 7** — Define `AgentState(TypedDict)` with fields: `contents`, `tools`, `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`, `tool_calls`.
- [ ] **Step 8** — Write `async def _model_node(state)`: call `await call_model(...)`, append the returned `content` to `contents`, increment `ai_calls`, accumulate tokens, append `ai_step()` to `steps`, store `tool_calls` and `reply`. Return the updated fields as a dict.
- [ ] **Step 9** — Write `async def _tool_node(state)` (closure over `session` and `asker_id`): iterate `state["tool_calls"]`, call `await call_tool(...)` for each, record timing, append `tool_step()` to `steps` and result to `tool_results`. Append `tool_reply(calls_and_results)` to `contents`. Return updated fields.
- [ ] **Step 10** — Write `_route(state)`: if `state["tool_calls"]` is non-empty and `state["ai_calls"] < MAX_AI_CALLS` return `"tool_node"`, else return `END`. No state changes.
- [ ] **Step 11** — In `answer()`, call `tools = await list_tools(session)` to get the tool list once.
- [ ] **Step 12** — Build the graph: `StateGraph(AgentState)`, add `"model_node"` and `"tool_node"` nodes, set entry point to `"model_node"`, add conditional edge from `"model_node"` using `_route`, add unconditional edge from `"tool_node"` back to `"model_node"`. Compile.
- [ ] **Step 13** — Seed the initial state with `contents` = `[types.Content(role="user", parts=[types.Part(text=text)])]`, `tools` = the tool list, and all counters/lists at zero/empty.
- [ ] **Step 14** — `await graph.ainvoke(initial_state)` and return the result fields.
