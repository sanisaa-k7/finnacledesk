# Requirements Verification Questions - Module 3a

## Question 1: Return format for claims
When returning claims as JSON, should we:

A) Return a JSON array of claim objects directly (what json.dumps returns) _(recommended)_
B) Wrap the array in an object like {"claims": [...]}
C) Return a newline-delimited JSON stream
D) Other (please describe)

**Why A is recommended:** The search_handbook tool returns `json.dumps(list)` directly. Following the same pattern keeps the server consistent. The test expects a list: `claims = run_with_mcp(lambda session: call_tool(...))`.

[Answer]: A

---

## Question 2: Sorting claims
When ordering claims "newest first", should we sort by:

A) expense_date descending (most recent expense date first) _(recommended)_
B) submitted_on descending (most recent submission first)
C) claim_id descending (assuming higher IDs are newer)
D) Other (please describe)

**Why A is recommended:** "Newest" for an expense claim typically means when the expense occurred, not when it was submitted. The test checks EXP-0031 (expense_date 2026-12-02) comes before EXP-0027 (expense_date 2026-11-20).

[Answer]: A

---

## Question 3: Handling unknown employee IDs
If the asker_id is not in employees.csv, should we:

A) Return an empty list (no claims found) _(recommended)_
B) Raise an error "Unknown employee"
C) Return all claims
D) Other (please describe)

**Why A is recommended:** The test `test_an_unknown_employee_gets_no_claims` expects `[]` for employee E999. An unknown employee simply has no claims to show.

[Answer]: A

---

## Question 4: Empty Pydantic model
To ensure the tool accepts no inputs, should we:

A) Create an empty Pydantic model with no fields defined _(recommended)_
B) Not use a Pydantic model at all
C) Use BaseModel directly without subclassing
D) Other (please describe)

**Why A is recommended:** The search_handbook tool uses `SearchHandbookInput(BaseModel)` with fields. Creating `GetMyExpenseClaimsInput(BaseModel)` with no fields maintains the pattern and explicitly validates "no inputs allowed."

[Answer]: A

---

## Question 5: Error message when asker is missing
When ctx.request_context.meta has no asker_id, the error should say:

A) "No asker provided" or "Missing asker information" _(recommended)_
B) "Unauthorized"
C) "Authentication required"
D) Other (please describe)

**Why A is recommended:** The test checks `assert "asker" in message.lower()`, so the error must mention "asker." Keep it simple and descriptive for debugging.

[Answer]: A

---

## Question 6: Field names in returned claims
Should the returned claim fields match:

A) Exactly the CSV column names (claim_id, employee_id, expense_date, etc.) _(recommended)_
B) camelCase (claimId, employeeId, expenseDate, etc.)
C) A simplified subset of fields
D) Other (please describe)

**Why A is recommended:** The test checks `assert field in claim` for the exact CSV column names. Keep the data structure simple - what's in the CSV is what's returned.

[Answer]: A

---

## Assumptions

1. **CSV structure is stable.** The expense_claims.csv has the columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

2. **All amounts are in rupees.** The tool description should state this explicitly.

3. **Dates are in YYYY-MM-DD format.** The CSV uses this format, and we'll preserve it in the JSON output.

4. **The tool is read-only.** It retrieves claims but doesn't modify them.

5. **The asker_id in meta matches employee_id in the CSV.** Both use the same format (e.g., "E012").

6. **Performance is not critical.** We're reading a small CSV file (6 claims). Loading all claims and filtering is acceptable.

7. **The CSV file exists and is readable.** If it doesn't exist, the tool should fail with an appropriate error.

8. **The decided_by field may be empty.** For pending claims, this field is blank in the CSV.
