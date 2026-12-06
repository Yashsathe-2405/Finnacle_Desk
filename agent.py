"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict  # Step 6

from google.genai import types
from langgraph.graph import END, StateGraph  # Step 6
from mcp import ClientSession

from model_tools import (  # Step 6
    ai_step,
    call_model,
    call_tool,
    list_tools,
    tool_reply,
    tool_step,
)

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


# Step 7 — the state that flows between nodes
class AgentState(TypedDict):
    contents: list        # conversation so far (list of types.Content)
    tools: list           # MCP tool descriptors, set once before the graph runs
    reply: str            # the model's last text answer
    steps: list           # ai_step / tool_step records in call order
    ai_calls: int         # number of AI calls made so far
    input_tokens: int     # summed across AI calls
    output_tokens: int    # summed across AI calls
    total_tokens: int     # summed across AI calls
    tool_results: list    # {"name": ..., "data": ...} for every tool call
    tool_calls: list      # FunctionCall objects from the last model reply


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Step 11 — fetch the tool list once; nodes close over it
    tools = await list_tools(session)

    # Step 8 — model node: one AI call, accumulate state
    async def _model_node(state: AgentState) -> dict:
        result = await call_model(state["contents"], state["tools"])
        usage = result["usage_metadata"]
        return {
            "contents": state["contents"] + [result["content"]],
            "reply": result["text"],
            "steps": state["steps"] + [ai_step(state["ai_calls"] + 1, result)],
            "ai_calls": state["ai_calls"] + 1,
            "input_tokens": state["input_tokens"] + usage["input_tokens"],
            "output_tokens": state["output_tokens"] + usage["output_tokens"],
            "total_tokens": state["total_tokens"] + usage["total_tokens"],
            "tool_calls": result["tool_calls"],
        }

    # Step 9 — tool node: call every tool the model requested, then feed results back
    async def _tool_node(state: AgentState) -> dict:
        calls_and_results = []
        new_steps = list(state["steps"])
        new_tool_results = list(state["tool_results"])

        for call in state["tool_calls"]:
            start = time.time()
            try:
                data = await call_tool(session, call.name, dict(call.args or {}), asker_id)
                result = data
            except Exception as exc:
                result = exc
                data = None

            elapsed = round(time.time() - start, 2)
            calls_and_results.append((call, result))
            new_steps.append(tool_step(call.name, result, elapsed))
            if data is not None:
                new_tool_results.append({"name": call.name, "data": data})

        return {
            "contents": state["contents"] + [tool_reply(calls_and_results)],
            "steps": new_steps,
            "tool_results": new_tool_results,
        }

    # Step 10 — routing edge: pure decision, no state changes
    def _route(state: AgentState) -> str:
        if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tool_node"
        return END

    # Step 12 — build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_node", _model_node)
    graph.add_node("tool_node", _tool_node)
    graph.set_entry_point("model_node")
    graph.add_conditional_edges("model_node", _route)
    graph.add_edge("tool_node", "model_node")
    compiled = graph.compile()

    # Step 13 — seed the initial state
    initial_state: AgentState = {
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
    }

    # Step 14 — run the graph and return the result
    final = await compiled.ainvoke(initial_state)
    return {
        "reply": final["reply"],
        "steps": final["steps"],
        "ai_calls": final["ai_calls"],
        "input_tokens": final["input_tokens"],
        "output_tokens": final["output_tokens"],
        "total_tokens": final["total_tokens"],
        "tool_results": final["tool_results"],
    }
