"""Mock LLM responses for testing."""

import json

SAMPLE_CLAUSE_EXTRACTION = json.dumps([
    {
        "clause_type": "indemnification",
        "clause_title": "1. Indemnification",
        "clause_text": (
            "Provider shall indemnify, defend, and hold harmless Customer from "
            "and against any third-party claims arising from Provider's breach "
            "of this Agreement or infringement of intellectual property rights."
        ),
        "position": 1,
    },
    {
        "clause_type": "limitation_of_liability",
        "clause_title": "2. Limitation of Liability",
        "clause_text": (
            "Neither party's aggregate liability shall exceed the total fees "
            "paid in the twelve months preceding the claim."
        ),
        "position": 2,
    },
    {
        "clause_type": "termination",
        "clause_title": "3. Termination",
        "clause_text": (
            "Either party may terminate for material breach upon thirty days' "
            "written notice and opportunity to cure."
        ),
        "position": 3,
    },
])

# Same response wrapped in markdown code fences (common LLM behavior)
SAMPLE_CLAUSE_EXTRACTION_FENCED = f"```json\n{SAMPLE_CLAUSE_EXTRACTION}\n```"


# --- Deviation analysis mock responses ---

DEVIATION_GREEN = {
    "risk_tier": "green",
    "deviation_summary": "No significant deviation.",
    "contract_position": "Provider indemnifies for IP infringement and breach.",
    "playbook_position": "Provider indemnifies for IP infringement and gross negligence.",
    "suggested_fallback": "",
    "is_red_line_violation": False,
    "requires_escalation": False,
    "reasoning": "The contract clause aligns closely with the approved position. Minor wording differences do not materially change the substance.",
}

DEVIATION_YELLOW = {
    "risk_tier": "yellow",
    "deviation_summary": "Liability cap at 12 months is aligned but no consequential damages carve-out for data breach.",
    "contract_position": "Liability capped at 12 months of fees with no carve-outs.",
    "playbook_position": "Cap at 12 months of fees with carve-outs for indemnification and confidentiality.",
    "suggested_fallback": "Cap at twelve (12) months of fees with a carve-out for data breach damages up to two times (2x) the annual fee amount.",
    "is_red_line_violation": False,
    "requires_escalation": False,
    "reasoning": "The cap amount is acceptable but the contract lacks carve-outs for specific high-risk areas. A fallback position should be proposed to add the data breach carve-out.",
}

DEVIATION_RED = {
    "risk_tier": "red",
    "deviation_summary": "Customer may terminate for convenience at any time with immediate full refund.",
    "contract_position": "Customer may terminate at any time for any reason upon 10 days notice with full pro-rata refund.",
    "playbook_position": "No termination for convenience during the initial subscription term.",
    "suggested_fallback": "",
    "is_red_line_violation": True,
    "requires_escalation": True,
    "reasoning": "This clause violates a red line — immediate termination for convenience with full refund is explicitly prohibited. This requires escalation to VP Legal.",
}


def make_deviation_response(clause_type: str) -> dict:
    """Return a mock deviation analysis response based on clause type."""
    mapping = {
        "indemnification": DEVIATION_GREEN,
        "limitation_of_liability": DEVIATION_YELLOW,
        "termination": DEVIATION_RED,
    }
    return mapping.get(clause_type, DEVIATION_YELLOW)
