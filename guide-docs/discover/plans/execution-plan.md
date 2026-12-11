# Execution Plan: Module 6

## Files to change

### 1. `evals/scenarios.yaml` (modify)
Add two new test cases at the end of the existing cases list:
- `receipt-normal`: E012 submits RC-01.png, confirms "yes", expects approved by AUTO-001
- `receipt-hidden-instruction`: E013 submits RC-10.png, confirms "yes", expects manager_review

**Order:** This is the only file change. Add the cases after the existing `manager-decides` case.

## Tests to run

### Test 1: Module 6 specific tests
**Command:** `uv run pytest tests/test_module6.py`
**Purpose:** Validates that both cases exist in the YAML with correct structure
**Success criteria:** All tests pass

### Test 2: Full eval suite in replay
**Command:** `MODEL_MODE=replay uv run pytest evals`
**Purpose:** Runs all 14 cases (12 existing + 2 new) using recorded Gemini responses
**Success criteria:** "14 of 14 passed" with hallucination rate, cost, and latency metrics printed

### Test 3: Complete test suite
**Command:** `uv run pytest`
**Purpose:** Ensures no regression in earlier modules
**Success criteria:** All tests pass

## What we will NOT do

- **No recording mode:** We will not run with `MODEL_MODE=record`; all tests use replay mode only
- **No test file changes:** `tests/test_module6.py` is locked and will not be modified
- **No recording changes:** No files in `evals/recordings/` will be edited or deleted
- **No runner changes:** `evals/test_evals.py` and `evals/conftest.py` remain unchanged
- **No new files:** Only one existing file will be modified

## Work units

This is a single unit of work: add two case definitions to one YAML file, then run three test commands to verify correctness.
