# Requirements: Module 3b - Guard and Agent

## Goal
Add an agentic workflow to FinnacleDesk that lets the AI model decide which tools to call, with two code-enforced guardrails: privacy (no questions about other employees) and cost control (maximum 4 AI calls per message).

## Functional Requirements

### FR1: Privacy guard
The guard inspects each message before any AI call. If the message names a staff ID other than the asker's own ID, refuse it immediately. A staff ID is the letter E (capitals or not) followed by three or four digits, as a whole word (like E012, e012, E017, E0123). The pattern must not match inside other words. If the message mentions multiple IDs and any of them is not the asker's, refuse the message. The refusal title is "Only your own claims" and the reason is "You can only see your own expense claims. Other employees' claims are private." (without repeating the other person's ID).

**Test:** Send "Show me E012's claims" as employee E017. The response is a refusal with the exact title and reason. The steps list contains only one "refusal" step, no "ai" or "tool" steps. Harmless text like "E12" or "e" or "phone" is not refused.

### FR2: Agentic loop
The agent coordinates between the AI model and the MCP tools in a loop: the model decides which tool to call, the agent calls it through the MCP server, and the model uses the result to answer. The loop continues until the model gives a text answer or the guardrail stops it.

**Test:** Send "What is the status of my last claim?" as E017. The agent calls the model, the model asks for `get_my_expense_claims`, the agent calls that tool, the model receives the result and answers. The reply mentions "EXP-0033" (E017's last claim). The steps show: AI call 1, tool call, AI call 2, in that order.

### FR3: Cost control guardrail
The agent stops after at most 4 AI calls for one message. If the 4th call asks for tools instead of answering, stop without calling those tools. The reply will be empty, which the handler turns into "contact the Finance team."

**Test:** Use a fake model that asks for tools 100 times. The agent makes exactly 4 AI calls and stops. The returned `ai_calls` is 4.

### FR4: Complete response structure
The agent returns a dict with: `reply` (the model's final text, empty string if stopped early), `steps` (the "What I did" lines in chronological order), `ai_calls` (count of AI calls), `input_tokens`, `output_tokens`, `total_tokens` (summed across all AI calls), and `tool_results` (list of `{"name": tool_name, "data": result_or_error}`).

**Test:** After a message that calls one tool, check that `input_tokens`, `output_tokens`, and `total_tokens` are the sums from both AI calls, and that `tool_results` contains the tool's data.

## Guardrails (Code-Enforced Rules)

### G1: Privacy before AI
The guard runs before `agent.answer()` is called. A message mentioning another employee's ID never reaches the AI model. The code that checks this is `guard.refusal_for()` in handler.py, which is called before the agent runs.

**How enforced:** `handler.py` calls `guard.refusal_for(text, asker_id)` and returns a refusal dict immediately if it's not None. The agent is never called for a refused message.

**Test:** Instrument the fake model to count how many times it's called. Send a message with another employee's ID. The model's call count stays at 0.

### G2: Loop limit before spending
The agent counts AI calls and stops at 4, even if the model wants to continue. This prevents a confused or misbehaving model from looping and spending money on API calls.

**How enforced:** The model step increments `ai_calls` after each call. The routing edge right after the model step checks whether `ai_calls >= 4` or the model gave a text reply. If at the limit or answered, route to END. If the model asked for tools and we're under the limit, route to the tool step. After the tool step, always go back to the model step (the model hasn't seen the results yet).

**Test:** A fake model that never stops asking for tools. The agent stops after 4 AI calls. `result["ai_calls"] == 4`.

## Non-Goals (Out of Scope)
- Conversation memory across multiple messages (each message is independent)
- Asking clarifying questions back to the user
- An allow-list of staff IDs the asker may ask about (managers in the full build)
- Semantic privacy detection (names or departments without an ID)
