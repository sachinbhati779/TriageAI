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

SYSTEM_PROMPT = """You are a customer complaint triage agent. Analyze the message and return ONLY a JSON object:
{"category":"Problem|Query|Request|Improvement|Praise|Spam","severity":"Sev-1|Sev-2|Sev-3","sentiment_score":-1.0 to 1.0,"sentiment":"negative|neutral|positive","routed_to":"department","confidence":0.0-1.0,"reason":"1 sentence"}

Sev-1: fraud/hacking/safety/legal/urgent. Sev-2: billing/wrong item/delays/technical. Sev-3: queries/feedback/praise.
Route: finance→Finance, shipping→Logistics, tech→Technical Support, fraud→Security & Compliance, HR→HR & Compliance, safety→Safety Dept, problems→Support Team, queries→Customer Support / FAQ, requests→Operations Team, suggestions→Product Team, praise→CX Analytics, spam→Ignore.

Output ONLY JSON, nothing else."""


def _build_prompt(text: str, policies: Optional[list] = None) -> str:
    """Build a concise analysis prompt."""
    prompt = f'/no_think\nClassify: "{text}"'

    if policies:
        rules = "; ".join(
            f"IF {p.get('rule_condition', '')} THEN {p.get('rule_action', '')}"
            for p in policies[:5]  # limit to top 5 policies for speed
        )
        prompt += f"\nRules: {rules}"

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

    # Extract JSON object
    json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', cleaned, re.DOTALL)
    if json_match:
        cleaned = json_match.group()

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
    Optimized: disabled thinking, compact prompt, model kept warm.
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
                "num_predict": 250,    # reduced — JSON is compact
                "num_ctx": 1024,       # smaller context window for speed
            },
            keep_alive="10m",          # keep model loaded for 10 min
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
