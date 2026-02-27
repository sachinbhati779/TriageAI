"""Policy-Aware Rule Engine — Matches text against enterprise policy rules."""
import re
from typing import Optional


def check_policies(text: str, policies: list) -> Optional[dict]:
    """
    Check text against all active policy rules.
    Returns the highest-priority matching rule's action, or None.
    
    Each policy has:
    - rule_condition: text pattern or keyword condition
    - rule_action: action to take (e.g., "Sev-1 — Escalate to Finance")
    - priority: higher = more important
    """
    text_lower = text.lower()
    matches = []

    for policy in policies:
        condition = policy.get("rule_condition", "").lower()
        if not condition:
            continue

        # Support various condition formats:
        # 1. Simple keyword: "refund pending"
        # 2. AND conditions: "refund AND delay"
        # 3. OR conditions: "fraud OR scam"
        # 4. Keyword lists: "refund, delay, pending"

        matched = False

        if " and " in condition:
            parts = [p.strip() for p in condition.split(" and ")]
            matched = all(part in text_lower for part in parts)
        elif " or " in condition:
            parts = [p.strip() for p in condition.split(" or ")]
            matched = any(part in text_lower for part in parts)
        elif "," in condition:
            parts = [p.strip() for p in condition.split(",")]
            matched = any(part in text_lower for part in parts)
        else:
            matched = condition in text_lower

        if matched:
            matches.append({
                "id": policy.get("id"),
                "condition": policy.get("rule_condition"),
                "action": policy.get("rule_action"),
                "priority": policy.get("priority", 1),
            })

    if not matches:
        return None

    # Return highest priority match
    matches.sort(key=lambda x: x["priority"], reverse=True)
    return matches[0]


def extract_rules_from_text(text: str) -> list[dict]:
    """
    Extract condition-action pairs from policy text (SOP documents).
    Uses pattern matching to find IF-THEN style rules and keyword policies.
    """
    rules = []

    # Pattern 1: IF ... THEN ... (various formats)
    if_then_patterns = [
        r'(?:if|when|whenever)\s+(.+?)\s*(?:then|→|->|:)\s*(.+?)(?:\.|$)',
        r'(?:if|when)\s+(.+?)\s*,\s*(?:then\s+)?(.+?)(?:\.|$)',
    ]

    for pattern in if_then_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
        for condition, action in matches:
            condition = condition.strip().strip('"\'')
            action = action.strip().strip('"\'')
            if len(condition) > 3 and len(action) > 3:
                rules.append({
                    "rule_condition": condition,
                    "rule_action": action,
                    "priority": _estimate_priority(action),
                })

    # Pattern 2: Bullet point rules "- condition: action"
    bullet_patterns = re.findall(
        r'[-•]\s*(.+?):\s*(.+?)(?:\n|$)', text, re.MULTILINE
    )
    for condition, action in bullet_patterns:
        condition = condition.strip()
        action = action.strip()
        if len(condition) > 3 and len(action) > 3:
            rules.append({
                "rule_condition": condition,
                "rule_action": action,
                "priority": _estimate_priority(action),
            })

    # Pattern 3: "keyword(s) → action" format
    arrow_patterns = re.findall(
        r'(.+?)\s*(?:→|->|=>)\s*(.+?)(?:\n|$)', text, re.MULTILINE
    )
    for condition, action in arrow_patterns:
        condition = condition.strip().strip('"\'- •')
        action = action.strip()
        if len(condition) > 3 and len(action) > 3 and condition not in [m["rule_condition"] for m in rules]:
            rules.append({
                "rule_condition": condition,
                "rule_action": action,
                "priority": _estimate_priority(action),
            })

    return rules


def _estimate_priority(action: str) -> int:
    """Estimate rule priority based on action keywords."""
    action_lower = action.lower()
    if any(kw in action_lower for kw in ["sev-1", "escalate", "immediate", "urgent", "critical"]):
        return 10
    if any(kw in action_lower for kw in ["sev-2", "priority", "high", "manager"]):
        return 7
    if any(kw in action_lower for kw in ["sev-3", "low", "feedback", "log"]):
        return 3
    return 5


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text content from a PDF file."""
    try:
        from PyPDF2 import PdfReader
        import io
        reader = PdfReader(io.BytesIO(file_bytes))
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    except Exception as e:
        return f"Error extracting PDF: {str(e)}"
