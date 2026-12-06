"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re  # Step 1

_STAFF_ID = re.compile(r"\b[Ee]\d{3}\b")  # Step 2


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    matches = _STAFF_ID.findall(text)  # Step 3
    for match in matches:              # Step 4
        if match.upper() != asker_id.upper():
            return {
                "title": "Access not permitted",
                "reason": "You can only view your own claims. Please ask the Finance team for help.",
            }
    return None  # Step 5
