# Code Generation Plan - Module 3a: The Claims Tool

## File: finnacle_mcp_server/server.py

### Step 1: Create the empty input model
- [x] Add after the SearchHandbookInput class
- [x] Define `class GetMyExpenseClaimsInput(BaseModel):`
- [x] Add docstring: "The checked input of get_my_expense_claims: none (the tool takes no arguments)."
- [x] Leave the class body empty (just `pass`)

**Why empty?** An empty Pydantic model validates that no arguments are passed. This prevents the AI model from specifying an employee_id, which would be a security hole.

### Step 2: Add required imports
- [x] Add `import csv` at the top with other imports
- [x] Add `from pathlib import Path` if not already present

**Why these imports?** We need csv.DictReader to parse the CSV file, and Path to construct the file path relative to the project root.

### Step 3: Declare the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] This goes after the search_handbook tool, before the end of the file

**Why this signature?** Following the search_handbook pattern. The Context parameter gives us access to request_context.meta where the asker_id lives. No other parameters = no way for the model to pass arguments.

### Step 4: Write the tool's docstring
- [x] Write a docstring that explains what the AI model will receive
- [x] Include: "Get the expense claims of the employee who is asking"
- [x] State: "Takes no input - automatically returns claims for the current employee"
- [x] List all fields: claim_id, employee_id, expense_date, vendor, category, amount (in rupees), status, decided_by, submitted_on
- [x] State: "Dates are in YYYY-MM-DD format"
- [x] State: "Claims are sorted newest first (by expense_date)"
- [x] State: "Returns a JSON array of claim objects"

**Why so detailed?** The model only sees the docstring when deciding whether to use the tool. It needs to know what data format to expect so it can correctly interpret the results.

### Step 5: Get asker_id and validate
- [x] Call the existing helper: `asker_id = asker_id_from(ctx)`
- [x] Check if None: `if asker_id is None:`
- [x] Raise error: `raise ValueError("No asker provided")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why validate asker_id?** The test `test_a_call_with_no_asker_is_refused` expects this to fail with an error mentioning "asker". This catches bugs where the desk forgets to set metadata.

### Step 6: Load claims from CSV
- [x] Build path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open file: `with open(claims_file, "r", encoding="utf-8") as f:`
- [x] Create DictReader: `reader = csv.DictReader(f)`
- [x] Convert to list: `all_claims = list(reader)`

**Why list(reader)?** DictReader is an iterator. We need to convert it to a list so we can filter and sort it. Each row becomes a dict with keys matching the CSV column names.

### Step 7: Filter to asker's claims
- [x] Filter: `my_claims = [c for c in all_claims if c["employee_id"] == asker_id]`

**Why list comprehension?** Simple and readable. We're checking each claim's employee_id against the asker_id from metadata.

### Step 8: Sort by expense_date descending
- [x] Sort: `my_claims = sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)`

**Why expense_date?** That's when the expense occurred, which is what "newest" means for expense claims. The test verifies EXP-0031 (2026-12-02) comes before EXP-0027 (2026-11-20).

### Step 9: Return as JSON
- [x] Return: `return json.dumps(my_claims, ensure_ascii=False)`

**Why ensure_ascii=False?** Vendor names might contain non-ASCII characters (Indian restaurant names with special characters). Keep them readable in the JSON.

---

## Code Structure Summary

```python
class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims: none (the tool takes no arguments)."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input - automatically returns claims for the current employee.
    
    Returns: a JSON array of expense claim objects, newest first (by expense_date).
    Each claim has: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor,
    category, amount (in rupees), status, decided_by, submitted_on (YYYY-MM-DD).
    """
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker provided")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    my_claims = [c for c in all_claims if c["employee_id"] == asker_id]
    my_claims = sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)
    
    return json.dumps(my_claims, ensure_ascii=False)
```

## Verification After Implementation

After writing the code, I will:
1. Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
2. Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033
3. Run `uv run tools_check.py --as E012` and verify it shows EXP-0031, EXP-0027 in that order
4. Run `uv run tools_check.py --as E999` and verify it shows empty list []
5. Run `uv run check.py` and verify all checks pass

## Total Changes
- Approximately 35 lines of code
- Empty Pydantic model (3 lines)
- Tool function with detailed docstring (30 lines)
- Two new imports (csv, Path if needed)
- All code added to finnacle_mcp_server/server.py after the search_handbook tool
- No changes to any other files

## Educational Note

This tool demonstrates the **principle of least privilege**: the model can only access what it absolutely needs. By giving the tool zero input parameters and reading the asker_id from system metadata, we ensure:

1. The model can call the tool (it has access)
2. The model cannot specify whose claims to fetch (it has no control)
3. Each employee sees only their own data (automatic isolation)

This pattern - reading identity from ambient context rather than from model-controlled arguments - is essential for building secure AI tools.
