# Code Generation Plan: Module 3b

## Steps

### guard.py
- [x] Import `re` for regex pattern matching
- [x] Define the staff ID pattern: `\b[Ee]\d{3,4}\b` (E or e, then 3-4 digits, as whole word)
- [x] In `refusal_for()`: use `re.findall()` to extract all staff IDs from the text
- [x] Normalize the asker_id to uppercase for comparison
- [x] Check if any found ID (normalized to uppercase) is different from the asker's ID
- [x] If yes, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- [x] Otherwise, return `None`

### agent.py
- [x] Import necessary modules: `TypedDict` from typing, `StateGraph`, `START`, `END` from langgraph.graph
- [x] Import `types` from google.genai
- [x] Import helpers from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `AgentState` TypedDict with fields: conversation, tools, reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results
- [x] Define `model_step(state)`: an async function that:
  - [x] Lists tools if not already set (`await list_tools(session)`)
  - [x] Calls the model with conversation and tools
  - [x] Appends the model's content to conversation
  - [x] Increments ai_calls
  - [x] Adds tokens to the totals
  - [x] Appends an ai_step to steps
  - [x] Sets reply if the model returned text
  - [x] Returns the updated state dict
- [x] Define `tool_step(state)`: an async function that:
  - [x] Gets the last message from conversation (the model's response)
  - [x] Extracts tool_calls from that message
  - [x] For each tool call, calls `call_tool()` with try/except to catch errors
  - [x] Appends each result to tool_results list
  - [x] Appends a tool_step to steps for each tool
  - [x] Creates tool_reply content and appends to conversation
  - [x] Returns the updated state dict
- [x] Define `should_continue(state)`: a function that:
  - [x] Returns "end" if ai_calls >= MAX_AI_CALLS
  - [x] Returns "end" if reply is not empty
  - [x] Returns "tools" if the last model message has tool_calls
  - [x] Otherwise returns "end"
- [x] In `answer()`:
  - [x] Store session and asker_id in a way accessible to the steps (use closure or pass via state metadata)
  - [x] Create initial state with conversation containing the user's message
  - [x] Build the StateGraph with AgentState
  - [x] Add "model" node with model_step
  - [x] Add "tools" node with tool_step
  - [x] Add edge from START to "model"
  - [x] Add conditional edge from "model" using should_continue: "tools" → "tools", "end" → END
  - [x] Add edge from "tools" to "model"
  - [x] Compile the graph
  - [x] Run the graph with initial state (await graph.ainvoke())
  - [x] Return the final state as a dict with the required fields

### Both files
- [x] Verify no syntax errors
- [x] Ensure all imports are correct
- [x] Check that the state is only modified in steps, not in edges
