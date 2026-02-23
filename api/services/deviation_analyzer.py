"""LLM-based deviation analysis: compare contract clauses against playbook positions."""

import logging

from api.services.llm_client import call_llm_json

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a contract review assistant. Your task is to compare a specific clause \
from an incoming contract against the company's approved negotiation playbook \
position for that clause type.

Analyze the contract clause and determine:
1. Whether it aligns with the approved position, or deviates.
2. The severity of any deviation (risk tier).
3. Whether it violates any red lines.
4. Whether escalation is required.
5. Which fallback position to suggest, if applicable.

Risk tier definitions:
- "green": Clause aligns with the approved position or is a minor, acceptable variation.
- "yellow": Clause deviates from approved position but a fallback position may be acceptable. Negotiation recommended.
- "red": Clause violates a red line or no acceptable fallback exists. Escalation required.

Return your analysis as a JSON object with these fields:
- "risk_tier": "green", "yellow", or "red"
- "deviation_summary": Brief description of the deviation (or "No significant deviation" if green)
- "contract_position": What the contract clause actually says (1-2 sentence summary)
- "playbook_position": What the playbook requires (1-2 sentence summary)
- "suggested_fallback": The recommended fallback language to propose, or "" if not applicable
- "is_red_line_violation": true or false
- "requires_escalation": true or false
- "reasoning": Detailed explanation of your assessment (2-4 sentences)

Return ONLY the JSON object. No additional text.\
"""

USER_PROMPT_TEMPLATE = """\
## Contract Clause

**Clause Type:** {clause_type}
**Clause Title:** {clause_title}

**Clause Text:**
{clause_text}

---

## Playbook Position for {clause_display_name}

**Approved Position:**
{approved_position}

**Acceptable Fallback Positions (in order of preference):**
{fallback_positions}

**Red Lines (non-negotiable — must NOT be accepted):**
{red_lines}

**Escalation Trigger:**
{escalation_trigger}

**Guidance Notes:**
{guidance_notes}

---

Analyze the contract clause against the playbook position and return your assessment as JSON.\
"""

UNMATCHED_CLAUSE_PROMPT = """\
## Contract Clause (No Matching Playbook Entry)

**Clause Type:** {clause_type}
**Clause Title:** {clause_title}

**Clause Text:**
{clause_text}

---

This clause type has no corresponding entry in the negotiation playbook. \
Assess the clause for any unusual or potentially risky provisions. \
Since there is no playbook position to compare against, flag this as "yellow" \
(manual review recommended) unless the clause contains clearly problematic terms, \
in which case flag as "red".

Return your assessment as JSON with the same fields. \
Set playbook_position to "No playbook entry for this clause type." \
Set suggested_fallback to "".\
"""


def analyze_clause(
    *,
    clause_type: str,
    clause_title: str,
    clause_text: str,
    playbook_entry: dict | None,
    api_key: str,
) -> dict:
    """Analyze a single clause against its playbook entry.

    Args:
        clause_type: The type classification of the clause.
        clause_title: The title of the clause as found in the document.
        clause_text: The full text of the clause.
        playbook_entry: Dict with playbook entry fields, or None if unmatched.
        api_key: Anthropic API key.

    Returns:
        Dict with deviation analysis fields.
    """
    if playbook_entry:
        fallbacks = playbook_entry.get("fallback_positions", [])
        red_lines = playbook_entry.get("red_lines", [])

        user_prompt = USER_PROMPT_TEMPLATE.format(
            clause_type=clause_type,
            clause_title=clause_title,
            clause_text=clause_text,
            clause_display_name=playbook_entry.get("clause_display_name", clause_type),
            approved_position=playbook_entry.get("approved_position", ""),
            fallback_positions="\n".join(f"- {f}" for f in fallbacks) if fallbacks else "None specified.",
            red_lines="\n".join(f"- {r}" for r in red_lines) if red_lines else "None specified.",
            escalation_trigger=playbook_entry.get("escalation_trigger", "None specified."),
            guidance_notes=playbook_entry.get("guidance_notes", "None."),
        )
    else:
        user_prompt = UNMATCHED_CLAUSE_PROMPT.format(
            clause_type=clause_type,
            clause_title=clause_title,
            clause_text=clause_text,
        )

    result = call_llm_json(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        api_key=api_key,
    )

    if not isinstance(result, dict):
        raise ValueError(f"Expected JSON object from LLM, got {type(result).__name__}")

    # Normalize and validate the result
    risk_tier = str(result.get("risk_tier", "yellow")).lower().strip()
    if risk_tier not in ("green", "yellow", "red"):
        risk_tier = "yellow"

    return {
        "clause_type": clause_type,
        "risk_tier": risk_tier,
        "deviation_summary": str(result.get("deviation_summary", "")),
        "contract_position": str(result.get("contract_position", "")),
        "playbook_position": str(result.get("playbook_position", "")),
        "suggested_fallback": str(result.get("suggested_fallback", "")),
        "is_red_line_violation": bool(result.get("is_red_line_violation", False)),
        "requires_escalation": bool(result.get("requires_escalation", False)),
        "reasoning": str(result.get("reasoning", "")),
    }


def compute_overall_risk_tier(deviations: list[dict]) -> str:
    """Compute the overall risk tier from a list of deviation results.

    Returns the highest risk tier: red > yellow > green.
    """
    tiers = {d.get("risk_tier", "green") for d in deviations}
    if "red" in tiers:
        return "red"
    if "yellow" in tiers:
        return "yellow"
    return "green"


def generate_executive_summary(deviations: list[dict]) -> str:
    """Generate a brief executive summary of the analysis results."""
    total = len(deviations)
    red_count = sum(1 for d in deviations if d.get("risk_tier") == "red")
    yellow_count = sum(1 for d in deviations if d.get("risk_tier") == "yellow")
    green_count = sum(1 for d in deviations if d.get("risk_tier") == "green")
    red_line_count = sum(1 for d in deviations if d.get("is_red_line_violation"))
    escalation_count = sum(1 for d in deviations if d.get("requires_escalation"))

    parts = [f"Analyzed {total} clause(s)."]

    if red_count:
        parts.append(f"{red_count} high-risk (red) issue(s) identified.")
    if yellow_count:
        parts.append(f"{yellow_count} moderate-risk (yellow) issue(s) requiring negotiation.")
    if green_count:
        parts.append(f"{green_count} clause(s) align with approved positions.")
    if red_line_count:
        parts.append(f"{red_line_count} red-line violation(s) detected.")
    if escalation_count:
        parts.append(f"{escalation_count} clause(s) require escalation.")

    return " ".join(parts)
