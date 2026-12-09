SS# Code Generation Plan - Module 1: The Gemini Call

## File: `gemini_client.py`

### Step 1: Create a helper function with retry logic
- [x] Define `_call_with_retry(message_text, system_instruction)` helper function
- [x] Apply `@retry` decorator from tenacity with:
  - `stop_after_attempt(3)`
  - `wait_exponential(multiplier=1, min=1, max=4)`
- [x] This helper will make the actual Gemini API call

**Why a helper?** The retry decorator needs to wrap the API call itself. By putting it in a separate function, we can measure the total duration (including retries) in the main `call_gemini()` function.

### Step 2: Implement the API call in the helper
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

**Why this structure?** This matches the task's exact specification for how to call Gemini. The `genai.Client` is created fresh each time (stateless, simple).

### Step 3: Implement the main call_gemini() function
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Record start time: `start_time = time.time()`
- [x] Try to call `_call_with_retry(message_text, system_instruction)`
- [x] If successful, capture the response
- [x] If all retries fail (tenacity raises `RetryError`), catch it and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
- [x] Record end time and calculate duration: `duration = time.time() - start_time`

**Why try/except?** When tenacity exhausts all retries, it raises `RetryError`. We catch this and convert it to our custom `GeminiAPIError` that the handler expects.

### Step 4: Extract response data
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Get token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why the hasattr check?** Some responses might not have text. We return empty string in that case (per approved Question 1 answer).

### Step 5: Build and return the result dict
- [x] Create result dict with three keys:
  - `"reply": reply`
  - `"usage_metadata": {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`
  - `"duration": duration`
- [x] Return the dict

**Why this structure?** This matches the return contract in the docstring and what `handler.py` expects.

### Step 6: Import RetryError
- [x] Add `from tenacity import retry, stop_after_attempt, wait_exponential, RetryError` at the top (modify existing tenacity import)

**Why?** We need `RetryError` to catch when retries are exhausted.

## Verification After Implementation

After writing the code, I will:
1. Run `uv run pytest tests/test_module1.py` and verify all tests pass
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify it prints a reply with real tokens > 0
3. Run `uv run check.py` and verify all checks pass
4. Test through the web API with a POST to `/api/chat`

## Code Structure Summary

```
call_gemini(message_text, system_instruction):
    start_time = now
    try:
        response = _call_with_retry(message_text, system_instruction)
    except RetryError:
        raise GeminiAPIError(...)
    duration = now - start_time
    extract reply and tokens from response
    return {reply, usage_metadata, duration}

@retry(stop_after_attempt(3), wait_exponential(...))
def _call_with_retry(message_text, system_instruction):
    client = genai.Client(api_key=...)
    config = types.GenerateContentConfig(system_instruction=...)
    response = client.models.generate_content(model=..., contents=..., config=...)
    return response
```

## Total Changes
- Approximately 30 lines of code
- Only the body of `call_gemini()` and one new helper function
- The `@traceable` decorator line stays unchanged
- All imports are already present except adding `RetryError` to the tenacity import
