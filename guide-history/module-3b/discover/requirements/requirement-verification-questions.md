# Requirements Verification Questions: Module 3b

## Questions

### 1. Staff ID pattern matching
The task says "names a staff ID other than the asker's (for example E012 or e012)". Should the guard:

A. Match only the exact pattern E followed by 3 digits (case-insensitive), like E012, e012, E999
B. Match any E followed by digits, including E12 or E0123  
C. Match only IDs that exist in employees.csv
D. Other (please describe)

**Recommended:** A - Match E followed by exactly 3 digits, case-insensitive. The tests show E012, e012, E013, E017, all 4 characters. This is simpler and faster than checking the CSV.

**Reason:** The pattern is consistent in the data and tests, and we don't need to validate that the ID exists, just that it's not the asker's.

[Answer]:A

### 2. Multiple IDs in one message
If a message contains "Show me E012's and E013's claims":

A. Refuse if any ID is different from the asker's
B. Refuse only if all IDs are different from the asker's
C. Allow if the asker's ID is among the mentioned IDs
D. Other (please describe)

**Recommended:** A - Refuse if any ID other than the asker's is mentioned. 

**Reason:** The guardrail is about privacy: an employee shouldn't ask about anyone else's claims, even if they also mention their own ID.

[Answer]: A

### 3. Refusal message tone
The refusal dict has a title and a reason. Should they:

A. Be formal and brief: "Unauthorized request", "You can only view your own expense claims"
B. Be friendly and helpful: "Privacy protected", "For privacy reasons, you can view only your own claims. Contact Finance for help with other requests."
C. Be technical: "Access denied", "Employee ID mismatch"
D. Other (please describe)

**Recommended:** B - Friendly and helpful, since this is a help desk speaking to employees.

**Reason:** The desk is meant to help, not block. A friendly refusal keeps the tone supportive.

[Answer]: B

### 4. Agent state structure
The agent's StateGraph needs to track the conversation, steps, usage, and results. Should the state TypedDict include:

A. Only what the return dict needs: reply, steps, ai_calls, tokens, tool_results
B. Also the conversation (list of Content objects) and tools list
C. Also intermediate fields like the last model response
D. Other (please describe)

**Recommended:** B - Include conversation, tools, and all return fields.

**Reason:** The conversation grows with each AI call and tool result. The edge needs to check ai_calls to decide whether to stop. Tools are listed once at the start.

[Answer]: B

### 5. Tool call failures
If `call_tool()` raises an error (for example if the MCP server is down):

A. Let the exception propagate and fail the whole message
B. Catch it, put the error in tool_results, and let the model see the error
C. Catch it, return a generic "tool failed" reply
D. Other (please describe)

**Recommended:** B - Pass the error to the model in the tool reply.

**Reason:** `model_tools.tool_reply()` already handles exceptions by putting them in the response as `{"error": str(result)}`. The model might be able to answer from other tools or give a helpful message.

[Answer]: B

### 6. When to stop the agent loop
The agent stops after 4 AI calls or when the model gives a text reply. Should it also stop:

A. When the model asks for a tool but we've hit the limit (don't call the tool)
B. After calling the tool even if we've hit the limit (the model hasn't seen the result yet)
C. Only when the model gives text (always call tools if requested, up to 4 AI calls)
D. Other (please describe)

**Recommended:** A - If we've made 4 AI calls, stop even if the last call asked for tools.

**Reason:** The guardrail is "at most 4 AI calls". If the 4th call asks for tools but doesn't answer, we've hit the limit and must stop. The reply will be empty, which the handler turns into "contact Finance team".

[Answer]: A

## Assumptions

1. **Staff ID format:** All staff IDs are E followed by 3 digits (like E012, E017). The pattern is case-insensitive (e012 matches E012).

2. **Asker ID is valid:** `handler.py` already checks that the asker's employee_id is in employees.csv before calling `guard.refusal_for()`, so we don't need to validate it again.

3. **LangGraph version:** The pinned version is `langgraph==1.2.16`, which supports `StateGraph`, `START`, `END`, and conditional edges.

4. **Tool results format:** Each tool result in the returned list is `{"name": tool_name, "data": result}` where result is what the tool returned (a list, dict, or other JSON data).

5. **Steps order:** The steps list grows in the order things happen: AI call 1, tool calls, AI call 2, tool calls, etc. Each step is a dict with "kind", "title", and optional "detail" and "seconds".

6. **Empty reply handling:** If the agent stops at the 4-call limit without a text reply, we return `reply=""`, and `handler.py` turns that into "I couldn't answer that here. Please contact the Finance team."

7. **No conversation memory:** Each message is independent. The conversation passed to the model starts with just the employee's question; there's no history from earlier messages.
