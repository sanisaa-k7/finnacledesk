# Execution Plan - Module 3a: The Claims Tool

## What We're Building
One MCP tool function: `get_my_expense_claims()` that securely returns an employee's own expense claims by reading who is asking from system metadata.

## Files to Change
1. **`finnacle_mcp_server/server.py`** - Add the get_my_expense_claims tool (following the search_handbook pattern)

## Files That Stay Locked
- `mcp_runtime.py` - handles MCP connections and passes asker_id in metadata
- `tools_check.py` - CLI tool to test the MCP tool
- `tests/test_module3a.py` - the test suite (locked, can't change)
- `data/expense_claims.csv` - synthetic claims data
- `data/employees.csv` - synthetic employee data
- All other files (handler.py, main.py, check.py, etc.)

## Tests to Write
None. The test file `tests/test_module3a.py` is given and locked. It has 7 tests:
1. `test_the_tool_exists` - verifies the tool is registered with MCP
2. `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
3. `test_claims_come_newest_first` - E012's claims are sorted by expense_date descending
4. `test_each_claim_has_the_described_fields` - all 8 CSV fields present, dates in YYYY-MM-DD
5. `test_the_tool_takes_no_inputs` - input schema has no properties
6. `test_a_call_with_no_asker_is_refused` - error when meta has no asker_id
7. `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

## Implementation Approach

### Step 1: Create the empty input model
Create a Pydantic model that accepts no fields:
```python
class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims: none (the tool takes no arguments)."""
    pass
```

**Why empty?** The model can't pass employee_id as an argument, so it can't request other employees' data. This is the security mechanism.

### Step 2: Declare the tool function
Add `@mcp.tool()` decorator and function signature following the search_handbook pattern:
```python
@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
```

**Why no input parameters?** Unlike search_handbook which has `question`, this tool intentionally has zero parameters. The Context is always present for reading metadata.

### Step 3: Write the tool's docstring
Write a detailed description for the AI model explaining:
- What the tool returns (employee's own expense claims)
- That it takes no input
- Each field and its format (dates YYYY-MM-DD, amounts in rupees)
- That claims are sorted newest first

**Why detailed?** The model only sees the docstring, so it needs to know what data it will get back and in what format.

### Step 4: Read asker_id from metadata
Inside the function:
```python
asker_id = asker_id_from(ctx)  # Uses the existing helper
if asker_id is None:
    raise ValueError("No asker provided")
```

**Why check for None?** Catches bugs where the desk forgets to set metadata. The test verifies this error path.

### Step 5: Load and filter claims
- Read data/expense_claims.csv using Python's csv module
- Parse each row into a dict (DictReader makes this easy)
- Filter to claims where `row["employee_id"] == asker_id`
- Convert to a list

**Why filter after loading?** The CSV is small (6 claims). Loading all and filtering is simpler than parsing twice.

### Step 6: Sort claims by expense_date descending
```python
claims = sorted(claims, key=lambda c: c["expense_date"], reverse=True)
```

**Why expense_date?** That's when the expense occurred, which is what "newest" means for claims.

### Step 7: Log and return JSON
- Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
- Return `json.dumps(claims, ensure_ascii=False)`

**Why ensure_ascii=False?** Vendor names might have non-ASCII characters (Indian restaurants, etc.). Keep them readable.

## What We're NOT Building
- Agent logic to decide when to use this tool (Module 3b)
- UI integration in the chat page (Module 3b)
- Write operations (approve/reject claims)
- Filtering by status, date range, or category
- Aggregation (total amount, count by category)
- Claims for other employees (manager view)
- Caching or performance optimization

## Validation Steps
1. Run `uv run pytest tests/test_module3a.py` - all 7 tests pass
2. Run `uv run tools_check.py --as E017` - shows EXP-0033, no other claims
3. Run `uv run tools_check.py --as E012` - shows EXP-0031 and EXP-0027 in that order
4. Run `uv run tools_check.py --as E999` - shows empty list (no error)
5. Run `uv run check.py` - all checks pass

## Estimated Scope
One MCP tool function, approximately 30-40 lines including:
- Empty Pydantic model (3 lines)
- Tool function signature and decorator (2 lines)
- Detailed docstring (8-10 lines)
- Read asker_id and check for None (3 lines)
- Load CSV and filter claims (8-10 lines)
- Sort and return (3 lines)

Total: single unit of work, follows existing pattern.

## Dependencies
All dependencies already installed:
- `mcp==1.30.0` (FastMCP for tool declaration)
- `pydantic` (input validation)
- Python standard library: `csv`, `json`, `logging`, `pathlib`

No new dependencies needed.

## Security Note
This tool demonstrates a critical security pattern: **ambient context**. The asker_id is ambient context - information the tool needs but the AI model shouldn't control. By reading it from metadata (set by the system) rather than from arguments (set by the model), we prevent the model from accessing other employees' data, even if it's confused or adversarially prompted.
