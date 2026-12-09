# Execution Plan - Module 1: The Gemini Call

## What We're Building
One function: `call_gemini(message_text, system_instruction)` in `gemini_client.py`. It calls Google's Gemini API with retry logic and returns the response with accurate token counts and timing.

## Files to Change
1. **`gemini_client.py`** - Fill in the body of `call_gemini()` (currently just raises NotImplementedError)

## Files That Stay Locked
- `handler.py` - already calls `call_gemini()` and handles errors
- `main.py` - the FastAPI server
- `ask.py` - the CLI tool
- `check.py` - the validation script  
- `ui/` - the chat page UI
- `tests/test_module1.py` - the test suite (locked, can't change)
- `pyproject.toml` - dependencies and versions

## Tests to Write
None. The test file `tests/test_module1.py` is given and locked. It has 7 tests:
1. `test_it_returns_the_answer` - checks reply field
2. `test_it_returns_the_real_token_counts` - checks usage_metadata with exact counts
3. `test_it_sends_the_question_and_the_instruction` - verifies API call parameters
4. `test_it_reports_how_long_the_call_took` - checks duration field
5. `test_a_failure_is_retried` - verifies retry on failure
6. `test_it_gives_up_after_three_attempts` - verifies 3 attempts max
7. `test_live_gemini_answers` - calls real Gemini (skipped unless RUN_LIVE=1)

## Implementation Approach

### Step 1: Add retry decorator
Apply tenacity's `@retry` decorator to a helper function that makes the actual API call:
- `stop_after_attempt(3)` 
- `wait_exponential(multiplier=1, min=1, max=4)`

### Step 2: Create Gemini client and call API
Inside the helper function:
- Create client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call API: `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`

### Step 3: Extract response data
From the response object:
- Text: `response.text`
- Tokens: `response.usage_metadata.prompt_token_count`, `candidates_token_count`, `total_token_count`

### Step 4: Measure duration
- Record start time before calling the helper
- Record end time after it returns or raises
- Calculate duration in seconds

### Step 5: Handle retry exhaustion
When all 3 attempts fail, tenacity raises its own exception. Catch it and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`.

### Step 6: Return the result
Return a dict with `reply`, `usage_metadata` (with the three token counts), and `duration`.

## What We're NOT Building
- Conversation history handling (future module)
- Image/multimodal support (future module)
- Streaming responses (not needed)
- Custom token counting (we use Gemini's numbers)
- Logging inside `call_gemini()` (handler already logs, LangSmith traces)
- Validation of message_text (handler checks for empty messages)

## Validation Steps
1. Run `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real tokens > 0
3. Run `uv run check.py` - all 7 checks pass
4. Test through the web UI: `POST /api/chat` with a test message

## Estimated Scope
One small function, approximately 25-30 lines of code including error handling. Single unit of work.
