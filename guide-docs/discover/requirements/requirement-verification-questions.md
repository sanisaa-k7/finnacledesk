# Requirements Verification Questions - Module 5

## Question 1: Token expiry boundary behavior
When a token's expiry time equals the current time (`now == expiry`), should the token be considered expired or still valid?

**Options:**
A. Expired (the token is no longer valid at the exact expiry moment) **[Recommended]**
B. Still valid (the token expires after the expiry time, not at it)
C. Other (please describe)

**Reason:** The test `test_an_expired_link_is_refused()` checks both `NOW - 1` (expired) and `NOW` (also expired), so "at or after" means expired includes the boundary. This matches the docstring "now is at or after the expiry".

[Answer]: A

---

## Question 2: Invalid token parts - claim ID format
The docstring says claim IDs "look like EXP-0035". Should `check_token()` validate that the claim ID matches this exact pattern (uppercase EXP, hyphen, digits)?

**Options:**
A. Yes, validate the pattern strictly (EXP-\d+) **[Recommended]**
B. No, accept any non-empty claim ID
C. Other (please describe)

**Reason:** The docstring explicitly states "claim IDs look like EXP-0035" as part of the form validation. The test uses only this format, suggesting strict validation protects against tokens crafted for other systems.

[Answer]:  A

---

## Question 3: Invalid token parts - decision values
The docstring says "the decision is approve or reject". Should `check_token()` validate that the decision is exactly one of these two words?

**Options:**
A. Yes, only "approve" and "reject" are valid **[Recommended]**
B. No, accept any non-empty decision string
C. Other (please describe)

**Reason:** The docstring explicitly lists the two valid values. The test `test_a_badly_formed_token_is_refused()` includes "pay" as an invalid decision, confirming strict validation is expected.

[Answer]: A

---

## Question 4: Signature comparison
The rules say to use `hmac.compare_digest()` instead of `==`. Should this apply to comparing the signatures only, or to other string comparisons in `check_token()`?

**Options:**
A. Only for comparing HMAC signatures (the security-sensitive comparison) **[Recommended]**
B. For all string comparisons in check_token()
C. Other (please describe)

**Reason:** `hmac.compare_digest()` prevents timing attacks where an attacker measures how long a comparison takes to guess the secret. This only matters for the signature itself. Comparing the decision string or claim ID with `==` is safe because those values are not secret.

[Answer]: A

---

## Question 5: Empty or whitespace-only tokens
How should `check_token()` handle an empty string or whitespace-only token?

**Options:**
A. Return ("invalid", "", "") **[Recommended]**
B. Raise an exception
C. Other (please describe)

**Reason:** The test `test_a_badly_formed_token_is_refused()` includes `""` (empty string) and expects `("invalid", "", "")`. Returning invalid is more robust than raising an exception for user input.

[Answer]: A

---

## Question 6: Record decision - concurrent clicks on different claims
If two managers click links for two different claims at the same time, should both decisions be recorded?

**Options:**
A. Yes, each claim is independent; the WHERE clause includes the claim_id **[Recommended]**
B. No, some global lock should prevent this
C. Other (please describe)

**Reason:** The "first click wins" rule applies per claim, not globally. The WHERE clause `claim_id = ? AND status = 'manager_review'` ensures each claim is updated independently. Two different claims can be decided at the same time without conflict.

[Answer]: A

---

## Assumptions

Based on the given files, docstrings, tests, and rules, I am making these assumptions:

1. **Token structure is fixed:** The token has exactly four parts separated by dots: `claim_id.decision.expiry.signature`. No additional parts or variations.

2. **Signature is lowercase hex:** The signature is always 64 lowercase hexadecimal characters (0-9, a-f), matching HMAC-SHA256 output format.

3. **Expiry is a Unix timestamp:** The expiry is an integer representing seconds since the Unix epoch (1970-01-01 UTC), and can be reasonably represented in 1-12 digits as the docstring specifies.

4. **Status values are exact:** The claim status "manager_review" is the exact string to check in the WHERE clause, and the new status values ("approved" or "rejected") are passed as the `new_status` parameter.

5. **No validation of claim existence:** `record_decision()` doesn't need to verify the claim exists before attempting the update. If the claim_id doesn't exist or is already decided, the row count will be 0.

6. **Transaction management:** `record_decision()` does not call `BEGIN`, `COMMIT`, or `ROLLBACK`. The caller (`approvals.py`) manages the transaction boundaries.

7. **No logging in links.py:** Since the rules say "never print, log or commit the key" and to change only `links.py`, the functions should not use logging at all, even for non-sensitive information.

Please review the questions and assumptions, and provide your answers in the [Answer]: lines above.
