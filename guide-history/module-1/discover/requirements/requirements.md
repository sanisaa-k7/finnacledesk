# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to reliably call Google's Gemini API, handle temporary failures with automatic retries, and return the response with accurate token counts and timing data.

## Functional Requirements

### FR1: Call Gemini API correctly
**What:** Send a message to Google Gemini using the google-genai library with the specified model, message, and system instruction.

**How:** Create a client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini it's FinnacleDesk)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct model, message, and system instruction are sent.

### FR2: Return accurate token counts
**What:** Read the actual token counts from Gemini's response - never estimate or calculate them.

**How:** Extract three counts from `response.usage_metadata`:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`  
- `total_token_count` → returned as `total_tokens`

These numbers matter because LangSmith uses them to calculate the cost of each call. The `@traceable` decorator automatically sends them to LangSmith.

**Test:** `test_it_returns_the_real_token_counts` checks that the returned `usage_metadata` dict contains the exact counts from the response.

### FR3: Return the response text
**What:** Extract Gemini's reply and return it in the `reply` field.

**How:** Read `response.text` and return it. If the response has no text or is empty, return an empty string (empty replies are valid - the handler will show them to the user).

**Test:** `test_it_returns_the_answer` checks that the `reply` field contains the response text.

### FR4: Measure total duration
**What:** Track how long the entire operation takes from start to finish, including all retries and waits between them.

**How:** Record the start time before the first attempt. Record the end time after success or final failure. Return the difference in seconds as a float. This tells employees how long their question actually took to answer.

**Test:** `test_it_reports_how_long_the_call_took` verifies that `duration` is a number >= 0.

### FR5: Retry any failure automatically
**What:** If a call fails (any exception), automatically try again. Make at most 3 attempts total, waiting a bit longer between each.

**How:** Use tenacity's `@retry` decorator with:
- `stop_after_attempt(3)` - stop after 3 total attempts
- `wait_exponential(multiplier=1, min=1, max=4)` - wait approximately 1s, then 2s, then 4s

Retry on any exception (RuntimeError, network errors, API errors, timeouts). Network calls fail in many ways - this makes the desk reliable even when Gemini is temporarily overloaded or the connection hiccups.

**Test:** `test_a_failure_is_retried` verifies that one failure leads to a second attempt that succeeds.

### FR6: Raise GeminiAPIError after 3 failed attempts
**What:** If all 3 attempts fail, give up and raise `GeminiAPIError`.

**How:** After the third failed attempt, the retry decorator stops. Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`. The handler (`handler.py`) catches this exception and shows a friendly message to the employee: "I apologize, but I'm having trouble connecting right now."

**Test:** `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts occur before `GeminiAPIError` is raised.

## Guardrails

### G1: Never expose the API key
**What must never happen:** The Gemini API key must never appear in logs, error messages, files, or console output.

**How we enforce it:** 
- Read the key only via `os.getenv("GEMINI_API_KEY")`, never by opening or printing `.env`
- Never log the key value
- Never write the key to any file
- The finish checklist includes a grep command that checks staged files for API key patterns

**Test:** Manual inspection during code review and the finish key-check command.

### G2: Preserve the @traceable decorator
**What must never happen:** The `@traceable` line above `call_gemini()` must not be modified or removed.

**How we enforce it:** The task explicitly states this line is given and must stay unchanged. LangSmith uses this decorator to capture token counts and calculate costs automatically.

**Test:** Visual inspection that the decorator line remains exactly as given.

### G3: Don't modify locked files
**What must never happen:** No changes to `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, or `pyproject.toml`.

**How we enforce it:** The execution plan lists only `gemini_client.py` as changing. The checklist verifies this.

**Test:** Execution plan checklist confirms only `gemini_client.py` changes.

## Return Value Contract

The function returns a dict with exactly these keys:

```python
{
    "reply": str,              # The response text from Gemini (empty string if none)
    "usage_metadata": {        # Token counts from response.usage_metadata
        "input_tokens": int,   # from prompt_token_count
        "output_tokens": int,  # from candidates_token_count
        "total_tokens": int    # from total_token_count
    },
    "duration": float          # Seconds elapsed, including retries and waits
}
```

## Success Criteria

The module is complete when:

1. All tests in `tests/test_module1.py` pass (live test skipped unless `RUN_LIVE=1`)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0
3. `uv run check.py` passes all 7 checks
4. No API keys are found in staged files

---

**Scope:** This module implements only `call_gemini()`. It does not add conversation history, image handling, or multi-turn dialog. Those are future modules.
