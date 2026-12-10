"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's execution."""
    conversation: list[types.Content]
    tools: list[dict]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    # Store session and asker_id for use in steps
    session: ClientSession
    asker_id: str


async def model_step(state: AgentState) -> dict:
    """Call the AI model with the current conversation and tools."""
    session = state["session"]
    
    # List tools if not already done
    tools = state.get("tools")
    if not tools:
        tools = await list_tools(session)
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Update conversation with the model's response
    conversation = state["conversation"] + [result["content"]]
    
    # Increment AI call count
    ai_calls = state["ai_calls"] + 1
    
    # Add tokens to totals
    usage = result["usage_metadata"]
    input_tokens = state["input_tokens"] + usage["input_tokens"]
    output_tokens = state["output_tokens"] + usage["output_tokens"]
    total_tokens = state["total_tokens"] + usage["total_tokens"]
    
    # Add step
    steps = state["steps"] + [ai_step(ai_calls, result)]
    
    # Set reply if the model gave text
    reply = result["text"] if result["text"] else state["reply"]
    
    return {
        "conversation": conversation,
        "tools": tools,
        "reply": reply,
        "steps": steps,
        "ai_calls": ai_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "tool_results": state["tool_results"],
        "session": session,
        "asker_id": state["asker_id"],
    }


async def tools_step(state: AgentState) -> dict:
    """Call the tools the model requested."""
    session = state["session"]
    asker_id = state["asker_id"]
    
    # Get the last message (the model's response with tool calls)
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    # Call each tool
    calls_and_results = []
    tool_results = list(state["tool_results"])
    steps = list(state["steps"])
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, asker_id)
            tool_results.append({"name": call.name, "data": result})
        except Exception as e:
            result = e
            tool_results.append({"name": call.name, "data": str(e)})
        
        calls_and_results.append((call, result))
        seconds = round(time.time() - start, 2)
        steps.append(tool_step(call.name, result, seconds))
    
    # Create the tool reply message
    tool_reply_content = tool_reply(calls_and_results)
    conversation = state["conversation"] + [tool_reply_content]
    
    return {
        "conversation": conversation,
        "tools": state["tools"],
        "reply": state["reply"],
        "steps": steps,
        "ai_calls": state["ai_calls"],
        "input_tokens": state["input_tokens"],
        "output_tokens": state["output_tokens"],
        "total_tokens": state["total_tokens"],
        "tool_results": tool_results,
        "session": session,
        "asker_id": asker_id,
    }


def should_continue(state: AgentState) -> str:
    """Decide whether to continue to tools, or end."""
    # Stop if we've hit the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return "end"
    
    # Stop if the model gave a text reply
    if state["reply"]:
        return "end"
    
    # Check if the model asked for tools
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    if has_tool_calls:
        return "tools"
    
    return "end"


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
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_step)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges(
        "model",
        should_continue,
        {"tools": "tools", "end": END}
    )
    graph.add_edge("tools", "model")
    
    # Compile
    compiled = graph.compile()
    
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": [],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
