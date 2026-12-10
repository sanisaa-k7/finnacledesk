# Requirements - Module 3a: The Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims, ensuring employees can never see other employees' claims regardless of how the question is phrased.

## Functional Requirements

### FR1: Return only the asker's claims
**What:** The tool returns expense claims for the employee who is asking, filtered by employee_id.

**How:** 
- Read asker_id from request metadata: `getattr(ctx.request_context.meta, "asker_id", None)`
- Load all claims from data/expense_claims.csv
- Filter to claims where employee_id == asker_id
- Return the filtered claims as a JSON array

**Why this matters:** This is the core security requirement. The asker_id comes from the system (mcp_runtime.py sets it in meta), never from the AI model. The model writes tool arguments but cannot specify which employee's claims to fetch.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033; `test_claims_come_newest_first` verifies E012 sees only their two claims.

### FR2: Return claims newest first
**What:** Sort claims by expense_date in descending order (most recent expense first).

**How:**
- After filtering to the asker's claims, sort by expense_date descending
- Python: `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

**Why this matters:** When an employee asks "what are my recent claims," they want to see the latest expenses first. The test verifies EXP-0031 (2026-12-02) appears before EXP-0027 (2026-11-20).

**Test:** `test_claims_come_newest_first` checks the order: `[c["claim_id"] for c in claims] == ["EXP-0031", "EXP-0027"]`.

### FR3: Include all claim fields in standard format
**What:** Each returned claim has all CSV fields with dates in YYYY-MM-DD format and amounts in rupees.

**How:**
- Return each claim as a dict with keys matching CSV columns exactly: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- Preserve the YYYY-MM-DD date format from the CSV
- Include all fields even if empty (like decided_by for pending claims)

**Why this matters:** The AI model needs complete information to answer questions like "how much did I claim last week" or "which claims are pending." The test checks all expected fields exist.

**Test:** `test_each_claim_has_the_described_fields` verifies all 8 fields are present and dates are YYYY-MM-DD format.

### FR4: Accept no inputs
**What:** The tool has zero input parameters - the AI model cannot specify any arguments when calling it.

**How:**
- Create an empty Pydantic model: `class GetMyExpenseClaimsInput(BaseModel): pass`
- Use this in the function signature (following the search_handbook pattern)
- MCP validates that callers send no arguments

**Why this matters:** This prevents the AI from requesting another employee's claims. If the model can't pass employee_id as an argument, it can't ask for E999's claims when the asker is E012.

**Test:** `test_the_tool_takes_no_inputs` checks the tool's input schema has no properties.

### FR5: Fail gracefully when asker is missing
**What:** If ctx.request_context.meta has no asker_id, raise an error that mentions "asker."

**How:**
- Check if asker_id is None
- Raise `ValueError("No asker provided")` or similar
- The error message must contain the word "asker" (lowercase or uppercase)

**Why this matters:** This catches integration bugs where the desk forgets to set meta. The error message helps developers debug.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool fails and the error mentions "asker."

### FR6: Return empty list for unknown employees
**What:** If the asker_id doesn't match any claims, return an empty JSON array `[]`.

**How:**
- After filtering, if the list is empty, return it as-is
- Don't raise an error for unknown employee IDs

**Why this matters:** A new employee with no claims yet, or a test with employee E999, should get an empty list not an error. This keeps the tool simple and consistent.

**Test:** `test_an_unknown_employee_gets_no_claims` expects `claims_for("E999") == []`.

## Guardrails

### G1: Never let an employee see other employees' claims
**What must never happen:** Employee E012 must never see claims belonging to E017, E013, or anyone else, regardless of what the AI model requests.

**How we enforce it:**
- The asker_id comes from system metadata (mcp_runtime.py sets it), not from function arguments
- The tool has no input parameters, so the model can't specify an employee
- We filter claims strictly by asker_id == employee_id

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` both verify strict filtering.

### G2: Never print to standard output
**What must never happen:** The tool must not write to stdout, which would break the MCP protocol.

**How we enforce it:**
- Use `logger.info()` for logging, not `print()`
- The logger is configured to write to stderr
- MCP communication happens over stdout, so any print breaks it

**Test:** Integration tests implicitly verify this - if we printed to stdout, the MCP connection would fail.

### G3: Don't modify given files
**What must never happen:** No changes to mcp_runtime.py, tests/test_module3a.py, tools_check.py, or the CSV files.

**How we enforce it:** Execution plan lists only finnacle_mcp_server/server.py as changing.

**Test:** Visual inspection and execution plan checklist.

## Return Value

A JSON string containing an array of claim objects, newest first:

```json
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": "1840",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  }
]
```

## Success Criteria

The module is complete when:

1. All tests in `tests/test_module3a.py` pass
2. `uv run tools_check.py --as E017` lists EXP-0033 and no other employee's claims
3. `uv run tools_check.py --as E012` lists only E012's two claims (EXP-0031, EXP-0027)
4. `uv run check.py` passes all checks
5. No API keys in staged files

---

**Scope:** This module implements only the get_my_expense_claims tool. It does not build the agent that decides when to use this tool (that's Module 3b) or integrate it into the chat page UI.

## How MCP Tools Work (Educational Context)

**Model Context Protocol (MCP)** lets AI models use tools:
1. The MCP server declares tools with names, descriptions, and input schemas
2. The AI model sees these declarations and can request tool calls
3. The model writes the tool's arguments (but not in this case - no inputs allowed!)
4. The server executes the tool and returns the result
5. The model incorporates the result into its answer

**Why no inputs here?** Security. If the model could pass employee_id as an argument, it might request other employees' data. By reading asker_id from system metadata (which the model never sees), we ensure the model can only fetch the current employee's claims.

**Why metadata?** The desk (mcp_runtime.py) knows who is logged in. It passes this in the request's _meta field. The tool reads it from ctx.request_context.meta. This is called "ambient context" - information the tool needs but the model shouldn't control.
