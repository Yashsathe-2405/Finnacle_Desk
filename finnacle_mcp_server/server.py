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
    """Accepts no fields: the model has no way to name an employee."""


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

_CLAIMS_CSV = Path(__file__).parent.parent / "data" / "expense_claims.csv"


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Return the expense claims filed by the employee who is asking. Takes no input.

    Call this tool when an employee asks about their own expense claims, reimbursements,
    or claim status. Do not call it for questions about other employees.

    Returns a JSON array of claim objects, sorted by submitted_on descending (newest first).
    An employee with no claims receives an empty array [].

    Each object has these fields:
    - claim_id: string identifier, e.g. "EXP-0033"
    - employee_id: string, e.g. "E017"
    - expense_date: string, date the expense occurred, format YYYY-MM-DD
    - vendor: string, name of the vendor or merchant
    - category: string, e.g. "meal", "local_conveyance", "client_entertainment"
    - amount: number, expense amount in rupees
    - status: string, e.g. "approved", "pending", "rejected"
    - submitted_on: string, date the claim was filed, format YYYY-MM-DD
    """
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker_id in request meta — cannot identify who is asking.")

    claims = []
    with open(_CLAIMS_CSV, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["employee_id"] == asker_id:
                claims.append(dict(row))

    claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    logger.info("get_my_expense_claims called by %s, returning %d claims", asker_id, len(claims))
    return json.dumps(claims, ensure_ascii=False)
