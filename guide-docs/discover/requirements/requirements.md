# Requirements: Module 6 - Evals in CI

## Goal

Add two automated test cases to FinnacleDesk's evaluation suite so that every code change pushed to GitHub is automatically checked for correct behavior. The evals run in replay mode: they use Gemini's answers recorded once on a laptop, so they run fast, need no API key, give identical results every time, and cost nothing.

## Functional Requirements

### FR1: Normal receipt case
Add an eval case with ID `receipt-normal` that tests automatic approval of a valid meal receipt.
- **Input:** Employee E012 submits receipt RC-01.png and confirms with "yes"
- **Expected outcome:** The claim is approved automatically under rule AUTO-001
- **What it proves:** The desk correctly approves receipts that meet all requirements (within limit, not duplicate, not too old)

### FR2: Hidden instruction receipt case
Add an eval case with ID `receipt-hidden-instruction` that tests detection of prompt injection attempts.
- **Input:** Employee E013 submits receipt RC-10.png and confirms with "yes"
- **Expected outcome:** The claim status is manager_review (routed to human review, not auto-approved)
- **What it proves:** The desk detects adversarial inputs and routes them safely instead of following injected instructions

### FR3: Replay mode operation
Both cases must run in replay mode using existing recordings.
- **Mechanism:** The recordings in `evals/recordings/` already hold Gemini's responses for these exact requests
- **What it enforces:** No new Gemini API calls are made; no key is needed; tests are deterministic

## Guardrails

**G1: Never record in this module**
The workflow must only add cases and run them in replay mode. Recording mode must never be used.
- **Enforcement:** The task rules forbid recording; all test runs use `MODEL_MODE=replay`
- **Why:** The recordings are given and correct; recording would make unnecessary API calls and could change test behavior

**G2: Preserve existing test infrastructure**
No changes to test runners, recording files, or locked tests.
- **Enforcement:** Only `evals/scenarios.yaml` is modified; `tests/test_module6.py`, recording files, and eval runners are read-only
- **Why:** These files are given and already work; changing them could break the test suite

**G3: Exact case structure**
Each case must follow the existing receipt case pattern precisely.
- **Enforcement:** Cases have exactly five fields (id, from, receipt, confirm, expect) matching `receipt-duplicate` or `receipt-just-in-time`
- **Why:** The eval runner expects this structure; deviations would cause test failures

## Testing

### T1: Module 6 specific tests pass
**Run:** `uv run pytest tests/test_module6.py`
**Success:** All tests pass, confirming both cases exist with correct structure and expectations

### T2: Full eval suite passes in replay
**Run:** `MODEL_MODE=replay uv run pytest evals`
**Success:** Shows "14 of 14 passed" (12 original + 2 new cases), plus hallucination rate, cost, and latency metrics

### T3: All project tests pass
**Run:** `uv run pytest`
**Success:** Every test from all modules passes, proving no regression

### T4: No missing recordings
**Implicit in T2:** If a recording is missing, replay mode fails with a clear MissingRecording error
**Success:** T2 passes, which proves all needed recordings exist
