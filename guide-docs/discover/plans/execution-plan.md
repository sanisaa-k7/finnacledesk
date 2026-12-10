# Execution Plan: Module 3b

## Files to Change

### 1. guard.py
Fill the `refusal_for(text, asker_id)` function. Use a regex to find staff IDs (E or e followed by 3-4 digits as whole words). If any ID other than the asker's is found, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`. Otherwise return None.

**Pattern:** `\b[Ee]\d{3,4}\b` - matches E or e, then exactly 3 or 4 digits, as a whole word (word boundaries prevent matching inside other words).

### 2. agent.py
Fill the `answer(session, text, asker_id)` function. Build a LangGraph StateGraph with:
- **State:** TypedDict with conversation (list of Content), tools (list of tool dicts), reply (str), steps (list), ai_calls (int), input_tokens/output_tokens/total_tokens (ints), and tool_results (list)
- **Model step:** Call `list_tools()` if tools not set. Call `call_model()` with conversation and tools. Append the model's Content to conversation. Increment ai_calls. Add tokens to totals. Add an ai_step. If the model gave text, set reply.
- **Tool step:** For each tool call, call `call_tool()` with the session and asker_id, catching exceptions. Add each result to tool_results and a tool_step. Append `tool_reply()` to conversation.
- **Routing edge after model step:** If ai_calls >= 4 or reply is not empty, go to END. If the model asked for tools, go to tool step. Otherwise END.
- **Edge after tool step:** Always go back to model step.

Start the conversation with `[types.Content(role="user", parts=[types.Part(text=text)])]`.

## Tests to Write
No new test files. The locked test file `tests/test_module3b.py` covers all requirements.

## What We Will Not Do
- Change any given files (handler.py, model_tools.py, mcp_runtime.py, tests/test_module3b.py)
- Add conversation memory or history handling
- Build an allow-list or manager override
- Add semantic detection of names or departments

## Order of Work
1. Implement `guard.refusal_for()` in guard.py (simpler, no dependencies)
2. Implement `agent.answer()` in agent.py (uses LangGraph and model_tools helpers)
3. Run tests and verify all success criteria
