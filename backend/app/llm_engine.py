"""Gemini + Ollama LLM Engine — AI-powered triage using cloud or local LLMs."""
import json
import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# ── Configuration ──
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:1.7b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Which LLM backend to prefer: "ollama", "gemini", or "auto" (try ollama → gemini)
LLM_BACKEND = os.getenv("LLM_BACKEND", "auto")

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

IMPORTANT: Return ONLY valid JSON. No markdown fences, no thinking, no explanation outside the JSON."""


def _build_prompt(text: str, policies: Optional[list] = None) -> str:
    """Build the analysis prompt with optional policy rules."""
    prompt = f'Analyze this customer message:\n\n"{text}"'

    if policies:
        rules_text = "\n".join(
            f"- IF {p.get('rule_condition', '')} THEN {p.get('rule_action', '')} (priority: {p.get('priority', 1)})"
            for p in policies
        )
        prompt += f"\n\nActive policy rules to consider (apply the highest-priority matching rule):\n{rules_text}"

    prompt += "\n\nReturn your analysis as a JSON object. Output ONLY the JSON, nothing else."
    return prompt


def _parse_llm_response(response_text: str) -> Optional[dict]:
    """Parse the LLM response into a structured dict."""
    cleaned = response_text.strip()

    # Strip markdown fences
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        cleaned = "\n".join(lines).strip()

    # Strip any <think>...</think> blocks (Qwen3 thinking)
    import re
    cleaned = re.sub(r'<think>.*?</think>', '', cleaned, flags=re.DOTALL).strip()

    # Try to find JSON object in the text
    json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', cleaned, re.DOTALL)
    if json_match:
        cleaned = json_match.group()

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        logger.warning("LLM returned invalid JSON: %s", response_text[:300])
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


def _attach_policy_info(result: dict, text: str, policies: Optional[list]) -> dict:
    """Attach policy rule match info to the result."""
    result["policy_triggered"] = None
    result["policy_rule_id"] = None
    if policies:
        from app.rule_engine import check_policies
        policy_match = check_policies(text, policies)
        if policy_match:
            result["policy_triggered"] = policy_match.get("action")
            result["policy_rule_id"] = policy_match.get("id")
    return result


# ══════════════════════════════════════════════════════════
# OLLAMA (Local LLM — Qwen3)
# ══════════════════════════════════════════════════════════

def _ollama_analysis(text: str, policies: Optional[list] = None) -> Optional[dict]:
    """Run analysis using a local Ollama model (Qwen3)."""
    try:
        import ollama

        prompt = _build_prompt(text, policies)

        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            options={"temperature": 0.1, "num_predict": 500},
        )

        response_text = response.get("message", {}).get("content", "")
        if not response_text:
            logger.warning("Ollama returned empty response")
            return None

        result = _parse_llm_response(response_text)
        if result:
            result = _attach_policy_info(result, text, policies)
        return result

    except Exception as e:
        logger.error("Ollama analysis failed: %s", str(e))
        return None


# ══════════════════════════════════════════════════════════
# GEMINI (Cloud LLM)
# ══════════════════════════════════════════════════════════

def _gemini_analysis(text: str, policies: Optional[list] = None) -> Optional[dict]:
    """Run analysis using Google Gemini."""
    if not GEMINI_API_KEY:
        return None

    try:
        from google import genai

        client = genai.Client(api_key=GEMINI_API_KEY)
        prompt = _build_prompt(text, policies)

        response = client.models.generate_content(
            model=GEMINI_MODEL,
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
            result = _attach_policy_info(result, text, policies)
        return result

    except Exception as e:
        logger.error("Gemini analysis failed: %s", str(e))
        return None


# ══════════════════════════════════════════════════════════
# MAIN ENTRY POINT
# ══════════════════════════════════════════════════════════

def llm_analysis(text: str, policies: Optional[list] = None) -> Optional[dict]:
    """
    Run LLM analysis on customer text.

    Backend priority (controlled by LLM_BACKEND env var):
    - "ollama": use local Ollama only
    - "gemini": use cloud Gemini only
    - "auto" (default): try Ollama first → fall back to Gemini

    Returns structured dict or None if all LLM calls fail
    (caller should fall back to keyword engine).
    """
    backend = LLM_BACKEND.lower()

    if backend == "ollama":
        return _ollama_analysis(text, policies)

    if backend == "gemini":
        return _gemini_analysis(text, policies)

    # Auto mode: try Ollama (local, free, fast) → Gemini (cloud)
    result = _ollama_analysis(text, policies)
    if result:
        return result

    result = _gemini_analysis(text, policies)
    if result:
        return result

    return None
