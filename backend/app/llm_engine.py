"""Ollama LLM Engine — AI-powered triage using local Qwen3 model (optimized)."""
import json
import os
import re
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# ── Configuration ──
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:1.7b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

SYSTEM_PROMPT = """You are a customer complaint triage classifier. Given a customer message, output ONLY a JSON object.

CATEGORIES (pick ONE):
- "Problem" = something is broken, not working, error, crashed, poor experience, negative complaint
- "Query" = asking a question, seeking information, tracking, how-to
- "Request" = wants an action: refund, cancel, return, replace, exchange, fix
- "Improvement" = feature suggestion, idea, "you should add", "would be nice"
- "Praise" = positive feedback, thank you, great service, love it
- "Spam" = irrelevant, ads, gibberish

SEVERITY:
- "Sev-1" = fraud, hacking, safety risk, legal threat, data breach, urgent/critical
- "Sev-2" = billing error, wrong item, broken product, delayed delivery, app crash, technical issue
- "Sev-3" = general question, suggestion, praise, low-priority feedback

ROUTING: Finance Department, Logistics Department, Technical Support, Security & Compliance, HR & Compliance, Safety Department, Support Team, Customer Support / FAQ, Operations Team, Product Team, CX Analytics, Ignore

EXAMPLES:
"website is not working" → {"category":"Problem","severity":"Sev-2","sentiment_score":-0.6,"sentiment":"negative","routed_to":"Technical Support","confidence":0.9,"reason":"Customer reports website outage"}
"how do I track my order" → {"category":"Query","severity":"Sev-3","sentiment_score":0.0,"sentiment":"neutral","routed_to":"Customer Support / FAQ","confidence":0.95,"reason":"Customer asking for order tracking info"}
"I want a refund" → {"category":"Request","severity":"Sev-2","sentiment_score":-0.3,"sentiment":"negative","routed_to":"Finance Department","confidence":0.9,"reason":"Customer requesting a refund"}
"add dark mode" → {"category":"Improvement","severity":"Sev-3","sentiment_score":0.2,"sentiment":"positive","routed_to":"Product Team","confidence":0.9,"reason":"Feature suggestion for dark mode"}
"great service thank you" → {"category":"Praise","severity":"Sev-3","sentiment_score":0.8,"sentiment":"positive","routed_to":"CX Analytics","confidence":0.95,"reason":"Positive customer feedback"}
"account hacked urgent" → {"category":"Problem","severity":"Sev-1","sentiment_score":-0.9,"sentiment":"negative","routed_to":"Security & Compliance","confidence":0.95,"reason":"Critical security incident"}

Output ONLY the JSON object. No explanation, no markdown."""


def _build_prompt(text: str, policies: Optional[list] = None) -> str:
    """Build the analysis prompt."""
    prompt = f'/no_think\nClassify this message: "{text}"'

    if policies:
        rules = "; ".join(
            f"IF {p.get('rule_condition', '')} THEN {p.get('rule_action', '')}"
            for p in policies[:5]
        )
        prompt += f"\nPolicy rules: {rules}"

    prompt += "\nJSON:"
    return prompt


def _parse_llm_response(response_text: str) -> Optional[dict]:
    """Parse the LLM response into a structured dict."""
    cleaned = response_text.strip()

    # Strip markdown fences
    if "```" in cleaned:
        cleaned = re.sub(r'```\w*\n?', '', cleaned).strip()

    # Strip <think>...</think> blocks
    cleaned = re.sub(r'<think>.*?</think>', '', cleaned, flags=re.DOTALL).strip()

    # Try direct parse first
    data = None
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Try to extract JSON object from mixed text
    if data is None:
        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', cleaned, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

    # Handle truncated JSON — try to close it
    if data is None and "{" in cleaned:
        fragment = cleaned[cleaned.index("{"):]
        # Add missing closing quote and brace
        for suffix in ['"}', '"}', '" }', '"}']:
            try:
                data = json.loads(fragment + suffix)
                break
            except json.JSONDecodeError:
                continue

    if data is None:
        logger.warning("LLM returned unparseable response: %s", response_text[:300])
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


def warmup_model() -> None:
    """Pre-load the model into Ollama's memory for faster first inference."""
    try:
        import ollama
        ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": "hi"}],
            options={"num_predict": 1},
            keep_alive="10m",
        )
        logger.info("Ollama model %s warmed up", OLLAMA_MODEL)
    except Exception as e:
        logger.warning("Model warmup failed: %s", str(e))


def llm_analysis(text: str, policies: Optional[list] = None) -> Optional[dict]:
    """
    Run LLM analysis using local Ollama (Qwen3).
    Returns structured dict or None on failure.
    """
    try:
        import ollama

        prompt = _build_prompt(text, policies)

        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            options={
                "temperature": 0.1,
                "num_predict": 300,
                "num_ctx": 2048,
            },
            keep_alive="10m",
        )

        response_text = response.get("message", {}).get("content", "")
        if not response_text:
            logger.warning("Ollama returned empty response")
            return None

        result = _parse_llm_response(response_text)
        if result:
            result["policy_triggered"] = None
            result["policy_rule_id"] = None

            if policies:
                from app.rule_engine import check_policies
                policy_match = check_policies(text, policies)
                if policy_match:
                    result["policy_triggered"] = policy_match.get("action")
                    result["policy_rule_id"] = policy_match.get("id")

        return result

    except Exception as e:
        logger.error("Ollama LLM analysis failed: %s", str(e))
        return None
