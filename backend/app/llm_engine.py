"""Gemini LLM Engine — AI-powered triage analysis using Google Gemini."""
import json
import os
import logging
from typing import Optional

from google import genai

logger = logging.getLogger(__name__)

# ── Configuration ──
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

SYSTEM_PROMPT = """You are an expert customer complaint triage agent for an enterprise support system.

Analyze the customer message and return a JSON object with these exact fields:
- "category": one of "Problem", "Query", "Request", "Improvement", "Praise", "Spam"
- "severity": one of "Sev-1" (critical/urgent), "Sev-2" (high), "Sev-3" (low/normal)
- "sentiment_score": a float from -1.0 (very negative) to 1.0 (very positive)
- "sentiment": one of "negative", "neutral", "positive"
- "routed_to": the department or team this should be routed to
- "confidence": a float from 0.0 to 1.0 indicating your confidence
- "reason": a concise 1-2 sentence explanation of your classification

Severity guidelines:
- Sev-1: fraud, hacking, safety/health risks, legal threats, payment failures, urgent issues, highly negative sentiment
- Sev-2: billing disputes, wrong items, delays, technical issues, moderately negative sentiment
- Sev-3: general queries, feedback, suggestions, praise, neutral/positive sentiment

Routing guidelines:
- Financial issues (refund, billing, payment) → Finance Department
- Shipping/delivery issues → Logistics Department
- Technical issues (app, website, login) → Technical Support
- Security issues (fraud, hacking) → Security & Compliance
- Harassment/HR issues → HR & Compliance
- Safety/health issues → Safety Department
- General problems → Support Team
- Queries/information requests → Customer Support / FAQ
- Action requests (cancel, return, exchange) → Operations Team
- Feature suggestions → Product Team
- Positive feedback → CX Analytics
- Spam → Ignore

IMPORTANT: Return ONLY valid JSON, no markdown, no explanation outside the JSON object."""


def _build_prompt(text: str, policies: Optional[list] = None) -> str:
    """Build the analysis prompt with optional policy rules."""
    prompt = f'Analyze this customer message:\n\n"{text}"'

    if policies:
        rules_text = "\n".join(
            f"- IF {p.get('rule_condition', '')} THEN {p.get('rule_action', '')} (priority: {p.get('priority', 1)})"
            for p in policies
        )
        prompt += f"\n\nActive policy rules to consider (apply the highest-priority matching rule):\n{rules_text}"

    prompt += "\n\nReturn your analysis as a JSON object."
    return prompt


def _parse_llm_response(response_text: str) -> Optional[dict]:
    """Parse the LLM response into a structured dict."""
    cleaned = response_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        cleaned = "\n".join(lines).strip()

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        logger.warning("LLM returned invalid JSON: %s", response_text[:200])
        return None

    required = ["category", "severity", "sentiment_score", "routed_to", "confidence", "reason"]
    for field in required:
        if field not in data:
            logger.warning("LLM response missing field: %s", field)
            return None

    valid_categories = {"Problem", "Query", "Request", "Improvement", "Praise", "Spam"}
    valid_severities = {"Sev-1", "Sev-2", "Sev-3"}

    if data["category"] not in valid_categories:
        data["category"] = "Query"
    if data["severity"] not in valid_severities:
        data["severity"] = "Sev-3"

    data["sentiment_score"] = max(-1.0, min(1.0, float(data["sentiment_score"])))
    data["confidence"] = max(0.0, min(1.0, float(data["confidence"])))

    if "sentiment" not in data:
        score = data["sentiment_score"]
        data["sentiment"] = "negative" if score <= -0.2 else "positive" if score >= 0.2 else "neutral"

    return data


def llm_analysis(text: str, policies: Optional[list] = None) -> Optional[dict]:
    """
    Run Gemini LLM analysis on customer text.
    Returns structured dict or None if LLM call fails (caller should fall back to keyword engine).
    """
    if not GEMINI_API_KEY:
        logger.info("No GEMINI_API_KEY set, skipping LLM analysis")
        return None

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        prompt = _build_prompt(text, policies)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.1,
                max_output_tokens=500,
            ),
        )

        if not response or not response.text:
            logger.warning("Gemini returned empty response")
            return None

        result = _parse_llm_response(response.text)
        if result:
            result["policy_triggered"] = None
            result["policy_rule_id"] = None

            # Check if any policy rule matches
            if policies:
                from app.rule_engine import check_policies
                policy_match = check_policies(text, policies)
                if policy_match:
                    result["policy_triggered"] = policy_match.get("action")
                    result["policy_rule_id"] = policy_match.get("id")

        return result

    except Exception as e:
        logger.error("Gemini LLM analysis failed: %s", str(e))
        return None
