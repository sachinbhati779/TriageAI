"""AI Engine — Robust 6-Category Classification with Informal Language Support."""
import re
from typing import Optional


# ══════════════════════════════════════════════════════════
# KEYWORD DICTIONARIES — extensive, covering formal + informal English
# ══════════════════════════════════════════════════════════

PROBLEM_KEYWORDS = [
    # Formal
    "broken", "error", "fail", "failed", "failing", "crash", "crashed", "bug",
    "not working", "doesn't work", "does not work", "dont work", "can't access",
    "cannot access", "issue", "wrong", "incorrect", "glitch", "defective",
    "malfunction", "down", "outage", "frustrated", "unusable", "stuck",
    "unresponsive", "freeze", "froze", "stopped", "unable", "problem",
    # Informal / casual
    "aint working", "ain't working", "not opening", "cant open", "wont open",
    "keeps crashing", "keeps failing", "always fails", "never works",
    "messed up", "screwed up", "messed", "ruined", "sucks", "worst",
    "terrible", "horrible", "pathetic", "useless", "garbage", "trash",
    "dead", "gone", "disappeared", "missing", "lost", "nothing happens",
    "doesnt load", "not loading", "blank", "empty page", "white screen",
    "shows error", "getting error", "throwing error", "stopped working",
    "went wrong", "something wrong", "somethings wrong", "whats wrong",
    "acting weird", "behaving strange", "weird", "strange", "odd",
    "no response", "not responding", "hanging", "slow", "very slow",
    "too slow", "taking forever", "takes too long", "loading forever",
    # Indian English informal
    "nahi ho raha", "nhi ho rha", "kaam nahi kar raha", "band ho gaya",
    "kharab", "tut gaya", "problem aa rahi", "dikkat", "issue aa raha",
]

QUERY_KEYWORDS = [
    # Formal
    "how", "what", "when", "where", "why", "which", "can i", "is it possible",
    "do you", "information", "tell me", "explain", "details", "wondering",
    "curious", "question", "clarify", "status", "track", "check",
    # Informal
    "how do i", "how to", "where is", "where can", "what is", "whats",
    "what's", "how come", "any idea", "anyone know", "does anyone",
    "is there", "are there", "can someone", "want to know",
    "looking for", "trying to find", "searching for", "need info",
    "plz tell", "pls tell", "batao", "bata do", "kaise", "kab",
    "kaha", "kya", "let me know", "update me", "any update",
    "what happened", "whats happening", "what about", "regarding",
]

REQUEST_KEYWORDS = [
    # Formal
    "refund", "cancel", "cancellation", "change", "update", "return",
    "exchange", "replace", "replacement", "please help", "need help",
    "assist", "resolve", "process", "want to", "i'd like", "i would like",
    "could you", "can you", "arrange", "reschedule", "undo",
    "delete my", "remove my", "transfer", "close my",
    # Informal
    "give me", "send me", "i want", "i need", "get me", "do something",
    "fix this", "fix it", "sort this", "sort it out", "handle this",
    "take care", "deal with", "help me", "help plz", "help pls",
    "pls help", "plz help", "plz fix", "pls fix", "need it done",
    "make it happen", "just do it", "get it done", "asap", "right now",
    "immediately", "urgently", "urgent", "do it now", "i request",
    "requesting", "kindly", "please", "plz", "pls",
    "give my money back", "money back", "return my money",
    "i want my money", "paisa wapas", "refund do", "cancel karo",
]

IMPROVEMENT_KEYWORDS = [
    # Formal
    "suggest", "suggestion", "feature", "add", "would be nice",
    "improve", "improvement", "enhancement", "wish", "idea",
    "it would help", "you should", "consider", "recommendation",
    "upgrade", "missing feature", "option to", "need a feature",
    # Informal
    "why dont you", "why don't you", "you guys should", "yall should",
    "it would be cool", "would be great", "would be awesome",
    "how about", "what if", "what about adding", "can we have",
    "we need", "there should be", "should have", "must have",
    "need better", "make it better", "could be better",
    "not enough", "more options", "add more", "include",
    "implement", "build", "create", "develop", "introduce",
]

PRAISE_KEYWORDS = [
    # Formal
    "thank", "thanks", "great", "awesome", "excellent", "love", "amazing",
    "appreciate", "wonderful", "fantastic", "good job", "well done",
    "impressed", "satisfied", "happy", "best", "perfect", "kudos",
    "keep it up", "brilliant", "outstanding",
    # Informal
    "thanku", "thank u", "thnx", "thnks", "thx", "ty",
    "so good", "really good", "very good", "too good", "damn good",
    "superb", "fabulous", "incredible", "phenomenal", "remarkable",
    "loved it", "love it", "im happy", "i'm happy", "so happy",
    "made my day", "very helpful", "so helpful", "extremely helpful",
    "nice work", "great work", "amazing work", "best ever",
    "5 stars", "five stars", "highly recommend", "recommended",
    "no complaints", "no issues", "everything works", "works great",
    "works perfectly", "smooth", "seamless", "flawless",
    "you guys rock", "you rock", "hats off", "respect",
    "bahut accha", "bahut badhiya", "mast", "zabardast",
]

SPAM_INDICATORS = [
    "buy now", "click here", "free money", "lottery", "congratulations you won",
    "act now", "limited time", "subscribe", "make money fast",
    "earn money", "work from home", "crypto", "bitcoin", "pills",
    "nigerian prince", "wire transfer", "inheritance",
    "asdfgh", "qwerty", "test test", "lorem ipsum", "xxx",
]


# ══════════════════════════════════════════════════════════
# CRITICAL & HIGH SEVERITY KEYWORDS
# ══════════════════════════════════════════════════════════

CRITICAL_KEYWORDS = [
    "fraud", "scam", "stolen", "hacked", "hack", "breach",
    "harassment", "threat", "threaten", "legal", "lawyer",
    "lawsuit", "court", "sue", "police", "fir",
    "urgent", "emergency", "immediately", "asap",
    "dangerous", "safety", "health risk", "injury", "life threatening",
    "payment failed", "payment not going", "payment stuck",
    "app down", "website down", "site down", "server down",
    "not delivered", "never delivered", "never received",
    "account hacked", "someone accessed", "unauthorized",
    "data leak", "data breach", "privacy", "leaked",
    "i will sue", "legal action", "consumer court", "consumer forum",
]

HIGH_SEVERITY_KEYWORDS = [
    "refund", "overcharged", "charged twice", "double charged",
    "wrong item", "wrong product", "wrong order",
    "never received", "lost package", "lost order",
    "broken", "damaged", "defective",
    "not working", "complaint", "escalate", "manager",
    "delayed", "late delivery", "still waiting", "been waiting",
    "dissatisfied", "disappointed", "unhappy", "angry",
    "repeated", "again and again", "multiple times", "nth time",
    "worst experience", "horrible experience", "terrible service",
    "no response", "no reply", "nobody responds", "ignored",
]


# ══════════════════════════════════════════════════════════
# SENTIMENT LEXICON (broad coverage)
# ══════════════════════════════════════════════════════════

NEGATIVE_WORDS = {
    "terrible": -0.9, "horrible": -0.9, "worst": -0.9, "awful": -0.8,
    "hate": -0.8, "disgusting": -0.7, "furious": -0.8, "angry": -0.7,
    "unacceptable": -0.8, "pathetic": -0.7, "useless": -0.7,
    "frustrated": -0.6, "annoyed": -0.5, "disappointed": -0.5,
    "unhappy": -0.5, "poor": -0.4, "bad": -0.4, "slow": -0.3,
    "confusing": -0.3, "mediocre": -0.3, "inconvenient": -0.4,
    "unreliable": -0.5, "ridiculous": -0.6, "scam": -0.8,
    "broken": -0.5, "failed": -0.5, "error": -0.4, "waste": -0.6,
    "sucks": -0.7, "trash": -0.7, "garbage": -0.7, "rubbish": -0.6,
    "crap": -0.6, "stupid": -0.5, "dumb": -0.5, "lame": -0.4,
    "annoying": -0.5, "irritating": -0.5, "painful": -0.5,
    "worse": -0.6, "ugly": -0.4, "boring": -0.3, "ruined": -0.6,
    "dislike": -0.4, "disagree": -0.2, "wrong": -0.3, "unfair": -0.5,
    "overpriced": -0.4, "expensive": -0.3, "rip": -0.5, "ripoff": -0.7,
    "never": -0.2, "nothing": -0.2, "nobody": -0.2, "nowhere": -0.2,
}

POSITIVE_WORDS = {
    "excellent": 0.8, "amazing": 0.8, "wonderful": 0.7, "great": 0.6,
    "good": 0.4, "happy": 0.5, "satisfied": 0.5, "love": 0.7,
    "perfect": 0.8, "helpful": 0.5, "thank": 0.4, "thanks": 0.4,
    "appreciate": 0.6, "best": 0.7, "fantastic": 0.8, "awesome": 0.7,
    "like": 0.3, "easy": 0.4, "quick": 0.4, "fast": 0.4, "smooth": 0.4,
    "improve": 0.2, "suggest": 0.2, "feature": 0.1, "idea": 0.2,
    "brilliant": 0.7, "outstanding": 0.8, "impressed": 0.6,
    "kudos": 0.6, "superb": 0.7, "fabulous": 0.7, "incredible": 0.7,
    "remarkable": 0.6, "phenomenal": 0.7, "flawless": 0.8,
    "nice": 0.4, "cool": 0.4, "lovely": 0.5, "beautiful": 0.5,
    "enjoy": 0.5, "fun": 0.4, "delightful": 0.6, "exciting": 0.5,
    "recommend": 0.5, "worth": 0.4, "reliable": 0.5,
}

INTENSIFIERS = {"very", "extremely", "really", "absolutely", "totally", "completely", "so", "super", "damn", "bloody", "freaking", "insanely", "incredibly"}
NEGATORS = {"not", "no", "never", "don't", "doesn't", "didn't", "won't", "can't", "isn't", "wasn't", "dont", "doesnt", "didnt", "wont", "cant", "isnt", "wasnt", "aint", "ain't", "neither", "nor", "hardly", "barely"}


# ══════════════════════════════════════════════════════════
# ROUTING
# ══════════════════════════════════════════════════════════

CATEGORY_ROUTING = {
    "Problem": "Support Team",
    "Query": "Customer Support / FAQ",
    "Request": "Operations Team",
    "Improvement": "Product Team",
    "Praise": "CX Analytics",
    "Spam": "Ignore",
}

KEYWORD_DEPARTMENTS = {
    "refund": "Finance Department",
    "payment": "Finance Department",
    "charged": "Finance Department",
    "billing": "Finance Department",
    "invoice": "Finance Department",
    "money": "Finance Department",
    "shipping": "Logistics Department",
    "delivery": "Logistics Department",
    "package": "Logistics Department",
    "tracking": "Logistics Department",
    "order": "Logistics Department",
    "login": "Technical Support",
    "password": "Technical Support",
    "website": "Technical Support",
    "app": "Technical Support",
    "crash": "Technical Support",
    "site": "Technical Support",
    "fraud": "Security & Compliance",
    "scam": "Security & Compliance",
    "hacked": "Security & Compliance",
    "harassment": "HR & Compliance",
    "safety": "Safety Department",
}


# ══════════════════════════════════════════════════════════
# CLASSIFICATION FUNCTION
# ══════════════════════════════════════════════════════════

def classify_text(text: str) -> tuple[str, float]:
    """Classify text into one of 6 categories. Works with formal AND informal English."""
    text_lower = text.lower().strip()

    # Normalize common informal patterns
    normalized = text_lower
    normalized = re.sub(r"[''`]", "'", normalized)
    normalized = re.sub(r"\s+", " ", normalized)

    scores = {
        "Problem": 0.0,
        "Query": 0.0,
        "Request": 0.0,
        "Improvement": 0.0,
        "Praise": 0.0,
        "Spam": 0.0,
    }

    # Keyword matching (substring-based, not exact word)
    for kw in PROBLEM_KEYWORDS:
        if kw in normalized:
            scores["Problem"] += 1.2 if " " in kw else 0.8

    for kw in QUERY_KEYWORDS:
        if kw in normalized:
            scores["Query"] += 1.2 if " " in kw else 0.8

    for kw in REQUEST_KEYWORDS:
        if kw in normalized:
            scores["Request"] += 1.2 if " " in kw else 0.8

    for kw in IMPROVEMENT_KEYWORDS:
        if kw in normalized:
            scores["Improvement"] += 1.2 if " " in kw else 0.8

    for kw in PRAISE_KEYWORDS:
        if kw in normalized:
            scores["Praise"] += 1.2 if " " in kw else 0.8

    for kw in SPAM_INDICATORS:
        if kw in normalized:
            scores["Spam"] += 3.0

    # ── Signal boosters ──

    # Question marks → Query
    qmarks = text.count("?")
    scores["Query"] += qmarks * 0.6

    # Exclamation → Problem or Request (frustration)
    exclmarks = text.count("!")
    scores["Problem"] += exclmarks * 0.3
    scores["Request"] += exclmarks * 0.1

    # ALL CAPS → Problem (anger)
    caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text.replace(" ", "")), 1)
    if caps_ratio > 0.5 and len(text) > 10:
        scores["Problem"] += 1.5

    # Short positive-only messages → Praise
    words = normalized.split()
    if len(words) <= 8:
        pos_count = sum(1 for w in words if w in POSITIVE_WORDS)
        if pos_count >= 2:
            scores["Praise"] += 2.0

    # ── Fallback: if no strong signal, use sentiment ──
    total = sum(scores.values())
    if total < 1.0:
        # Run quick sentiment check
        sentiment = analyze_sentiment(text)
        if sentiment <= -0.3:
            scores["Problem"] += 1.0
        elif sentiment >= 0.3:
            scores["Praise"] += 0.8
        elif qmarks > 0:
            scores["Query"] += 1.0
        else:
            scores["Query"] += 0.5  # Default fallback

    total = sum(scores.values())
    if total == 0:
        return "Query", 0.5

    category = max(scores, key=scores.get)
    confidence = scores[category] / total
    confidence = min(0.98, max(0.4, confidence))

    return category, round(confidence, 2)


# ══════════════════════════════════════════════════════════
# SENTIMENT ANALYSIS
# ══════════════════════════════════════════════════════════

def analyze_sentiment(text: str) -> float:
    """Analyze sentiment. Returns -1.0 to 1.0. Works with informal English."""
    text_lower = text.lower()
    words = re.findall(r'\b\w+\b', text_lower)

    score = 0.0
    word_count = 0

    for i, word in enumerate(words):
        val = 0.0
        if word in NEGATIVE_WORDS:
            val = NEGATIVE_WORDS[word]
        elif word in POSITIVE_WORDS:
            val = POSITIVE_WORDS[word]
        else:
            continue

        # Negator check (previous 3 words)
        for j in range(max(0, i - 3), i):
            if words[j] in NEGATORS:
                val = -val * 0.5
                break

        # Intensifier check
        for j in range(max(0, i - 2), i):
            if words[j] in INTENSIFIERS:
                val *= 1.5
                break

        score += val
        word_count += 1

    if word_count == 0:
        # Heuristic: ALL CAPS or many exclamation marks = negative
        caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text.replace(" ", "")), 1)
        excl_count = text.count("!")
        if caps_ratio > 0.5 and len(text) > 10:
            return -0.5
        if excl_count >= 3:
            return -0.3
        return 0.0

    normalized = score / word_count
    return round(max(-1.0, min(1.0, normalized)), 2)


def determine_sentiment_label(score: float) -> str:
    """Convert numeric sentiment to label."""
    if score <= -0.2:
        return "negative"
    elif score >= 0.2:
        return "positive"
    return "neutral"


# ══════════════════════════════════════════════════════════
# SEVERITY ASSIGNMENT
# ══════════════════════════════════════════════════════════

def assign_severity(
    text: str,
    sentiment: float,
    category: str,
    policy_override: Optional[str] = None
) -> str:
    """Assign severity. Praise = always Sev-3."""
    text_lower = text.lower()

    if category == "Praise":
        return "Sev-3"
    if category == "Spam":
        return "Sev-3"

    if policy_override and "Sev-1" in policy_override:
        return "Sev-1"
    if policy_override and "Sev-2" in policy_override:
        return "Sev-2"

    for kw in CRITICAL_KEYWORDS:
        if kw in text_lower:
            return "Sev-1"

    if sentiment <= -0.6:
        return "Sev-1"

    for kw in HIGH_SEVERITY_KEYWORDS:
        if kw in text_lower:
            if sentiment <= -0.3:
                return "Sev-1"
            return "Sev-2"

    if sentiment <= -0.3:
        return "Sev-2"

    if category == "Improvement":
        return "Sev-3"
    if category == "Query" and sentiment >= -0.1:
        return "Sev-3"

    return "Sev-3"


# ══════════════════════════════════════════════════════════
# ROUTING
# ══════════════════════════════════════════════════════════

def route_department(text: str, category: str, severity: str) -> str:
    """Route ticket to team."""
    text_lower = text.lower()

    if category == "Spam":
        return "Ignore"
    if category == "Praise":
        return "CX Analytics"

    for keyword, dept in KEYWORD_DEPARTMENTS.items():
        if keyword in text_lower:
            if severity == "Sev-1":
                return f"Escalation - {dept}"
            return dept

    return CATEGORY_ROUTING.get(category, "General Support")


# ══════════════════════════════════════════════════════════
# REASON GENERATION
# ══════════════════════════════════════════════════════════

def generate_reason(text: str, category: str, severity: str, sentiment: float, policy_triggered: Optional[str]) -> str:
    """Generate short human-readable reason."""
    parts = []

    if policy_triggered:
        parts.append(f"Policy rule triggered: {policy_triggered}")

    reason_map = {
        "Praise": "Customer expressed positive feedback/appreciation",
        "Spam": "Message flagged as irrelevant/spam content",
        "Problem": "Customer reported a problem or service failure",
        "Request": "Customer is requesting a specific action",
        "Query": "Customer is seeking information or clarification",
        "Improvement": "Customer suggested a feature enhancement",
    }
    parts.append(reason_map.get(category, f"Classified as {category}"))

    if severity == "Sev-1":
        text_lower = text.lower()
        if any(kw in text_lower for kw in ["payment", "fraud", "legal", "urgent", "lawsuit", "hacked"]):
            parts.append("Critical keywords detected")
        if sentiment <= -0.6:
            parts.append("Highly negative sentiment detected")
    elif severity == "Sev-2" and sentiment <= -0.3:
        parts.append("Moderately negative tone")

    return ". ".join(parts)


# ══════════════════════════════════════════════════════════
# FULL PIPELINE
# ══════════════════════════════════════════════════════════

def full_analysis(text: str, policies: list = None) -> dict:
    """Run the complete analysis pipeline. Uses LLM if available, falls back to keyword engine."""
    # ── Try LLM-powered analysis first ──
    try:
        from app.llm_engine import llm_analysis
        llm_result = llm_analysis(text, policies)
        if llm_result:
            return llm_result
    except Exception:
        pass  # Fall through to keyword engine

    # ── Fallback: keyword-based analysis ──
    # Step 1: Classify
    category, confidence = classify_text(text)

    # Step 2: Sentiment
    sentiment = analyze_sentiment(text)
    sentiment_label = determine_sentiment_label(sentiment)

    # Step 3: Policy rules
    policy_triggered = None
    policy_rule_id = None
    if policies:
        from app.rule_engine import check_policies
        policy_result = check_policies(text, policies)
        if policy_result:
            policy_triggered = policy_result.get("action")
            policy_rule_id = policy_result.get("id")

    # Step 4: Severity
    severity = assign_severity(text, sentiment, category, policy_triggered)

    # Step 5: Route
    department = route_department(text, category, severity)

    # Step 6: Reason
    reason = generate_reason(text, category, severity, sentiment, policy_triggered)

    # Confidence boost on strong signals
    if abs(sentiment) > 0.5:
        confidence = min(0.98, confidence + 0.05)

    return {
        "category": category,
        "severity": severity,
        "sentiment_score": sentiment,
        "sentiment": sentiment_label,
        "routed_to": department,
        "policy_triggered": policy_triggered,
        "policy_rule_id": policy_rule_id,
        "confidence": confidence,
        "reason": reason,
    }

