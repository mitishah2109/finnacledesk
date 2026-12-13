"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Pattern: word boundary, E or e, one or more digits, word boundary
    pattern = r'\b[Ee]\d+\b'
    found_ids = re.findall(pattern, text)
    
    if not found_ids:
        return None
    
    # Normalize to uppercase for comparison
    asker_normalized = asker_id.upper()
    for found_id in found_ids:
        if found_id.upper() != asker_normalized:
            return {
                "title": "Access Restricted",
                "reason": "You can only view your own expense claims and information. Questions about other employees' data are not permitted."
            }
    
    return None
