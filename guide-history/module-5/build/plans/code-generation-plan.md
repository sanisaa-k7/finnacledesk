# Code Generation Plan: Module 5

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` (for pattern validation in check_token)

## Step 2: Implement sign() function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC-SHA256 digest using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as lowercase hexadecimal string using `.hexdigest()`

## Step 3: Implement make_token() function
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload by joining claim_id, decision, and expires_at with dots
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

## Step 4: Implement check_token() function
- [x] Remove the `raise NotImplementedError` line
- [x] Strip whitespace from token and handle empty string case (return invalid)
- [x] Split token by dots and verify exactly 4 parts (return invalid if not)
- [x] Extract the four parts: claim_id, decision, expiry_str, provided_signature
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex (return invalid if not)
- [x] Validate decision is exactly "approve" or "reject" (return invalid if not)
- [x] Validate expiry_str is 1-12 digits using regex `^\d{1,12}$` (return invalid if not)
- [x] Validate provided_signature is exactly 64 hex characters using regex `^[0-9a-f]{64}$` (return invalid if not)
- [x] Parse expiry_str to integer
- [x] Rebuild the payload from first three parts and call `sign(payload, key)` to get expected_signature
- [x] Compare provided_signature with expected_signature using `hmac.compare_digest()` (return invalid if not equal)
- [x] Check if `now >= expiry` (return expired if true)
- [x] Return `("ok", claim_id, decision)` if all checks pass

## Step 5: Implement record_decision() function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor returned by execute
- [x] Check `cursor.rowcount` to see if exactly 1 row was updated
- [x] Return `True` if rowcount is 1, `False` otherwise

## Step 6: Run module 5 tests
- [ ] Run `uv run pytest tests/test_module5.py -v`
- [ ] Verify all 9 tests pass
- [ ] Fix any failures before proceeding

## Step 7: Run all tests
- [ ] Run `uv run pytest -v`
- [ ] Verify all tests from earlier modules still pass
- [ ] Fix any regressions

## Step 8: Test with approvals.py commands
- [ ] Run `uv run approvals.py list` to see waiting claims with links
- [ ] Copy an Approve link from the output
- [ ] Run `uv run approvals.py decide "<approve_link>"` to record the decision
- [ ] Verify output is "Decision recorded: approved"
- [ ] Run the same command again
- [ ] Verify output is "Decision already recorded"

## Step 9: Run code quality checks
- [ ] Run `uv run check.py`
- [ ] Verify all checks pass
- [ ] Fix any linting or formatting issues
