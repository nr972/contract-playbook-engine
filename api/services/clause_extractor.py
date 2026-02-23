"""LLM-based clause identification and extraction from contract text."""

import logging

from api.services.llm_client import call_llm_json

logger = logging.getLogger(__name__)

# Clause types that the extractor knows about. These must match the
# clause_type values used in playbook entries.
KNOWN_CLAUSE_TYPES = [
    "indemnification",
    "limitation_of_liability",
    "ip_ownership",
    "warranties",
    "termination",
    "data_protection",
    "confidentiality",
    "governing_law",
    "assignment",
    "insurance",
]

SYSTEM_PROMPT = """\
You are a contract analysis assistant. Your task is to identify and extract \
individual clauses from a contract document.

For each clause you identify, classify it into one of these clause types:
{clause_types}

If a clause does not fit any of these types, classify it as "other".

Return your analysis as a JSON array. Each element must have these fields:
- "clause_type": one of the types listed above, or "other"
- "clause_title": the heading or title of the clause as it appears in the document
- "clause_text": the full text of the clause (include all sub-sections)
- "position": integer indicating the order in which the clause appears (starting at 1)

Rules:
- Extract ALL substantive clauses from the contract.
- Preserve the original text exactly — do not paraphrase or summarize.
- If a clause spans multiple paragraphs or sub-sections, include all of them.
- Preambles, recitals, and signature blocks are not clauses — skip them.
- If you find multiple clauses of the same type, include them all with the same type.
- Return ONLY the JSON array. No additional text or explanation.\
"""

USER_PROMPT_TEMPLATE = """\
Extract and classify all clauses from the following contract:

---
{contract_text}
---

Return the result as a JSON array.\
"""


def extract_clauses(contract_text: str, api_key: str) -> list[dict]:
    """Extract and classify clauses from contract text using the LLM.

    Args:
        contract_text: The full text of the contract.
        api_key: Anthropic API key.

    Returns:
        A list of dicts with keys: clause_type, clause_title, clause_text, position.

    Raises:
        ValueError: If the LLM response cannot be parsed.
    """
    system = SYSTEM_PROMPT.format(
        clause_types="\n".join(f"- {ct}" for ct in KNOWN_CLAUSE_TYPES)
    )
    user = USER_PROMPT_TEMPLATE.format(contract_text=contract_text)

    result = call_llm_json(
        system_prompt=system,
        user_prompt=user,
        api_key=api_key,
        max_tokens=8192,
    )

    if not isinstance(result, list):
        raise ValueError(f"Expected a JSON array from LLM, got {type(result).__name__}")

    clauses = []
    for i, item in enumerate(result):
        clauses.append({
            "clause_type": str(item.get("clause_type", "other")).lower().strip(),
            "clause_title": str(item.get("clause_title", "")),
            "clause_text": str(item.get("clause_text", "")),
            "position_in_document": item.get("position", i + 1),
        })

    return clauses
