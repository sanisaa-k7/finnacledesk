# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on empty or malformed response
If Gemini returns a response with status 200 but an empty text field or missing usage_metadata, should we:

A) Treat it as a success and return empty reply with zero tokens _(recommended)_
B) Treat it as a failure and retry
C) Raise GeminiAPIError immediately without retry
D) Other (please describe)

**Why A is recommended:** The API succeeded technically. An empty reply is valid; the handler can show it to the user. This keeps the retry logic focused on connection and service errors.

[Answer]:A

## Question 2: Error types to retry
Which errors should trigger a retry (up to 3 attempts total)?

A) All exceptions (RuntimeError, ValueError, network errors, API errors) _(recommended)_
B) Only HTTP 5xx errors (503, 500, etc.) and network timeouts
C) Only the specific errors that the test file uses (RuntimeError)
D) Other (please describe)

**Why A is recommended:** Network calls can fail in many ways (connection drops, DNS issues, timeouts). Retrying any exception makes the desk more reliable. If the error is permanent (like invalid API key), 3 quick attempts won't hurt.

[Answer]:A

## Question 3: Wait times between retries
The task says "wait a little longer each time" with example `wait_exponential(multiplier=1, min=1, max=4)`. Should we:

A) Use exactly those tenacity parameters: multiplier=1, min=1, max=4 _(recommended)_
B) Use longer waits: multiplier=2, min=2, max=10
C) Use shorter waits: multiplier=0.5, min=0.5, max=2
D) Other (please describe)

**Why A is recommended:** The task prompt specifies these values. They give us waits of approximately 1s, 2s, 4s, which is reasonable for a service that might be briefly overloaded.

[Answer]:A

## Question 4: Duration measurement
The function must return the duration in seconds. Should this duration include:

A) Total time including all retries and waits _(recommended)_
B) Only the time of the successful call
C) Only the Gemini API call time, excluding retry waits
D) Other (please describe)

**Why A is recommended:** The user wants to know how long their question took to answer. If we tried 3 times with waits, that's part of the real experience. `handler.py` shows this duration to the employee.

[Answer]:A

## Question 5: GeminiAPIError message
When all 3 attempts fail, what message should GeminiAPIError contain?

A) A generic message: "Gemini API unavailable after 3 attempts" _(recommended)_
B) The last exception's message: e.g., "503 The model is overloaded"
C) A detailed message listing all attempts
D) Other (please describe)

**Why A is recommended:** The task says "raise GeminiAPIError with a short message." `handler.py` shows a friendly message to the employee anyway, so we don't need error details in the exception message.

[Answer]:A

## Question 6: Logging
Should `call_gemini()` log its activity (retries, failures, token counts)?

A) No, stay silent; the `@traceable` decorator sends data to LangSmith _(recommended)_
B) Yes, log each retry at INFO level
C) Yes, log failures at ERROR level
D) Other (please describe)

**Why A is recommended:** The module's scope is narrow: call Gemini and return the result. The existing `logger` in the file is used elsewhere but not referenced in the task. `handler.py` already logs the token counts. LangSmith captures the trace.

[Answer]:A

## Assumptions

1. **Library versions in pyproject.toml are correct.** The task says to trust them. I will use them as given unless I find they don't exist on PyPI.

2. **The `@traceable` decorator line stays exactly as written.** The task says it's given and must not change.

3. **Only `gemini_client.py` changes.** All other files (handler.py, main.py, ask.py, check.py, tests/test_module1.py) are locked.

4. **The test file defines the contract.** If `call_gemini()` passes all tests in `test_module1.py`, it meets the requirements.

5. **API key security is enforced by never reading .env.** We use `os.getenv()` only, and never print, log, or write the key value.

6. **The function signature and return type are specified in the docstring.** `call_gemini(message_text: str, system_instruction: str) -> dict` with keys: `reply`, `usage_metadata` (with `input_tokens`, `output_tokens`, `total_tokens`), and `duration`.
