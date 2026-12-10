"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims: none (the tool takes no arguments)."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input - automatically returns claims for the current employee.
    
    Returns: a JSON array of expense claim objects, newest first (by expense_date).
    Each claim has: claim_id (string like EXP-0031), employee_id (string like E012),
    expense_date (YYYY-MM-DD format), vendor (string), category (string like "meal" or
    "local_conveyance"), amount (string in rupees), status (string like "approved" or
    "pending"), decided_by (string like AUTO-001 or empty for pending), submitted_on
    (YYYY-MM-DD format).
    
    Example: [{"claim_id": "EXP-0031", "employee_id": "E012", "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma", "category": "meal", "amount": "1840", "status": "approved",
    "decided_by": "AUTO-001", "submitted_on": "2026-12-02"}]
    """
    # Step 5: Get asker_id and validate
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker provided")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 6: Load claims from CSV
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Step 7: Filter to asker's claims
    my_claims = [c for c in all_claims if c["employee_id"] == asker_id]
    
    # Step 8: Sort by expense_date descending (newest first)
    my_claims = sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)
    
    # Step 9: Return as JSON
    return json.dumps(my_claims, ensure_ascii=False)
