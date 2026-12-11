# Execution Plan: Module 5

## Files to Change

### 1. `links.py` - Add implementations to four functions
**Order:** Implement in this sequence because later functions depend on earlier ones.

1. **`sign(payload, key)`** - Foundation function used by make_token and check_token
   - Import `hmac` and `hashlib` modules at the top
   - Encode payload as UTF-8 bytes
   - Create HMAC-SHA256 digest using the key
   - Return digest as 64 lowercase hex characters

2. **`make_token(claim_id, decision, expires_at, key)`** - Builds tokens using sign()
   - Join first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` on this payload
   - Return the four-part token: `payload.signature`

3. **`check_token(token, key, now)`** - Most complex function; validates using sign()
   - Handle empty/whitespace tokens: return `("invalid", "", "")`
   - Split token by dots; must have exactly 4 parts
   - Validate each part's format using regex for claim_id and simple checks for the rest
   - Extract claim_id, decision, expiry_str, provided_signature
   - Recompute expected signature using `sign()` on first three parts
   - Compare signatures using `hmac.compare_digest()` (timing-attack safe)
   - If signature invalid: return `("invalid", "", "")`
   - Check expiry: if `now >= expiry` return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** - Database update with WHERE guard
   - Execute UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Get row count from cursor
   - Return `True` if row count is 1 (first click), `False` if 0 (already decided or doesn't exist)

## Tests to Run

1. **Module 5 unit tests:** `uv run pytest tests/test_module5.py`
   - 9 test functions covering all four functions
   - Must all pass before moving to integration tests

2. **All project tests:** `uv run pytest`
   - Ensures earlier modules still work
   - No regressions introduced

3. **Terminal command tests:** 
   - `uv run approvals.py list` - Shows waiting claims with links
   - `uv run approvals.py decide "<approve_link>"` - Records decision
   - Second run of same command - Shows "already recorded"

4. **Code quality:** `uv run check.py`
   - Linting and format checks
   - Must pass all lines

## What Will Not Be Done

- No changes to given files: `approvals.py`, `approval_pages.py`, `tests/test_module5.py`
- No web interface changes (the pages already work; they just call these functions)
- No additional test files (the locked tests are sufficient)
- No database schema changes (the claims table already has the status and decided_by fields)
- No new CLI commands (approvals.py already has list and decide commands)
- No configuration or environment variable handling (the key path is managed by approvals.py)

## Verification Strategy

Each function will be verified in isolation:
- `sign()`: Tests verify correct HMAC-SHA256 output for known inputs
- `make_token()`: Tests verify correct token structure 
- `check_token()`: Tests verify all validation paths (good, changed, wrong key, bad form, expired)
- `record_decision()`: Tests verify first/second click behavior with in-memory database

Then integration verification through the approvals.py commands tests the full flow with the real database.
