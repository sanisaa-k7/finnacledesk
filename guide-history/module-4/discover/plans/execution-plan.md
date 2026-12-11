# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises NotImplementedError).

**Changes:**
- Parse the expense_date string to a `datetime.date` object
- Build a set of normalized (vendor, date) pairs from earlier_claims for duplicate checking
- Check FIN-001: compare claim amount against the meal limit for the employee's grade
- Check FIN-003: calculate days between expense_date and today, refuse if > 30 days
- Check FIN-008: look up (normalized_vendor, expense_date) in the earlier_claims set
- Return the decision dict with "refused"/"approved"/"manager_review", decided_by, and three checks

**Why only this file:** The task specifies "Change only `claim_rules.py`". All other files are given and working.

## Tests to Run

### Module 4 tests
`uv run pytest tests/test_module4.py` — the locked tests for this module's functionality.

### All tests
`uv run pytest` — verify no earlier modules broke.

### Integration test
`uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` — should return "Approved automatically (AUTO-001)".

### Code quality
`uv run check.py` — verify formatting, types, and style.

## What We Will Not Do

- **No changes to test_module4.py:** It is locked. If we want additional tests, we add them in a new file.
- **No changes to claim_decision.py:** It already gathers inputs and calls decide_claim(); we don't need to touch it.
- **No changes to other given files:** receipt_reader.py, receipt_flow.py, claims_store.py, handler.py are already working.
- **No extra features:** The module asks only for decide_claim(); suggestions for improvements go in one line at Finish, not built now.

## Work Units

**Unit 1:** Implement `decide_claim()` with the three rules, run all four success criteria tests, and verify every line passes.

This is a single, focused unit: one function in one file.
