# Requirements: Module 5 - Signed Links and First Click Wins

## Goal
Implement four security functions in `links.py` that enable the manager to approve or reject expense claims through signed links. The links cannot be forged or altered, and only the first decision counts, even if multiple clicks arrive simultaneously.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign()` function creates a cryptographic signature of a payload using HMAC-SHA256.
- **Input:** A payload string and a secret key (bytes)
- **Output:** 64 lowercase hexadecimal characters representing the HMAC-SHA256 digest
- **Test:** `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex` verifies the signature matches the expected HMAC-SHA256 output for a known payload and key, produces different outputs for different payloads or keys, and contains only hex characters.

### FR2: Token Creation
The `make_token()` function builds a signed token with four parts separated by dots: `claim_id.decision.expiry.signature`.
- **Input:** Claim ID (e.g., "EXP-0035"), decision ("approve" or "reject"), expiry time (Unix timestamp as integer), and secret key
- **Output:** A complete token string with the signature covering the first three parts
- **Test:** `uv run pytest tests/test_module5.py::test_a_good_link_works` verifies the token has the correct structure (four parts separated by dots) and that `check_token()` accepts it.

### FR3: Token Validation
The `check_token()` function validates a token's form, signature, and expiry.
- **Input:** A token string, the secret key, and the current time (Unix timestamp)
- **Output:** A tuple `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired"
- **Validation rules:**
  - Claim ID must match pattern `EXP-\d+` (uppercase EXP, hyphen, digits)
  - Decision must be exactly "approve" or "reject"
  - Expiry must be 1-12 digits
  - Signature must be exactly 64 hexadecimal characters (0-9, a-f)
  - The signature must match the HMAC-SHA256 of `claim_id.decision.expiry` (compared using `hmac.compare_digest()` to prevent timing attacks)
  - The token is expired if `now >= expiry`
- **Return values:**
  - "invalid" with empty strings if form is wrong or signature doesn't match
  - "expired" with the claim_id and decision if signature is valid but time has passed
  - "ok" with the claim_id and decision if everything is valid
- **Tests:**
  - `test_a_changed_letter_is_refused` verifies any altered character invalidates the token
  - `test_a_link_signed_with_another_key_is_refused` verifies wrong keys are rejected
  - `test_a_badly_formed_token_is_refused` verifies malformed tokens return "invalid"
  - `test_an_expired_link_is_refused` verifies tokens at or after expiry return "expired"

### FR4: First Click Wins
The `record_decision()` function records the manager's decision only if the claim is still waiting for review.
- **Input:** A database connection, claim ID, and new status ("approved" or "rejected")
- **Output:** `True` if this was the first click (decision recorded), `False` if someone already decided
- **Implementation:** One UPDATE statement with WHERE clause: `claim_id = ? AND status = 'manager_review'`. The row count tells whether the update happened.
- **Behavior:** Does not commit; the caller manages the transaction
- **Tests:**
  - `test_the_first_click_records_the_decision` verifies the first click updates the status and sets decided_by to "manager"
  - `test_a_second_click_changes_nothing` verifies a second click returns False and leaves the database unchanged
  - `test_a_claim_that_is_not_waiting_is_never_changed` verifies claims with other statuses are not modified

## Guardrails

### G1: Signature Security - Timing Attack Prevention
**What must never happen:** An attacker measuring comparison times must not be able to guess parts of the signature.

**How code enforces it:** The signature comparison uses `hmac.compare_digest()` instead of `==`. This function takes constant time regardless of where strings differ, preventing timing attacks where an attacker measures how long the comparison takes to deduce correct characters.

**Test:** Code review in the execution plan will verify `hmac.compare_digest()` is used. The test `test_a_link_signed_with_another_key_is_refused` verifies wrong signatures are always rejected.

### G2: Race Condition Prevention - Concurrent Clicks
**What must never happen:** Two simultaneous clicks on Approve and Reject (or Approve twice) must not both succeed or leave the claim in an inconsistent state.

**How code enforces it:** The database UPDATE includes `status = 'manager_review'` in its WHERE clause. Only one update can succeed; the second finds no matching row. This is atomic at the database level, preventing race conditions even if two clicks arrive at exactly the same millisecond.

**Test:** `test_a_second_click_changes_nothing` runs the function twice and verifies only the first returns True. While the test is single-threaded, the WHERE clause enforcing this is visible in code review.

### G3: Key Confidentiality
**What must never happen:** The secret signing key must never appear in logs, terminal output, committed code, or error messages.

**How code enforces it:** The key is passed as a parameter and used only inside `hmac.new()`. The functions in `links.py` have no print or logging statements. The key file `data/approval.key` is already in `.gitignore`.

**Test:** The Finish checklist includes a key-scanning command that searches staged files for key patterns. `git check-ignore data/approval.key` confirms the key file is excluded from version control.

## Scope
This module implements only the four functions in `links.py`. The given files (`approvals.py`, `approval_pages.py`, and `tests/test_module5.py`) are not modified.
