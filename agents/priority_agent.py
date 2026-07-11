"""
Priority Agent
--------------
Role: SLA & Business Impact Assessor
Goal: Assign High/Medium/Low priority using sentiment, VIP status,
      SLA impact, and business-critical keywords, so the most urgent
      tickets are handled first.
Backstory: A former SLA compliance manager who knows exactly which
      combinations of signals predict customer churn risk.
Tools: LLM (live) or rule-based scoring (offline fallback)
Decision criteria:
      - Angry/Frustrated sentiment -> raises priority
      - VIP customer -> raises priority
      - High-priority keywords (security, duplicate charge, cannot access) -> High
      - Otherwise Medium/Low based on general negativity
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from services.llm_service import complete_or_none, safe_json_parse
from config.settings import PRIORITIES, PROMPTS_DIR
from utils.constants import HIGH_PRIORITY_KEYWORDS
from utils.helpers import contains_any


class PriorityAgent:
    role = "Priority Agent"
    goal = "Assign ticket priority based on sentiment, VIP status, and business impact."

    def __init__(self):
        self.system_prompt = (PROMPTS_DIR / "priority_prompt.txt").read_text()

    def run(self, message: str, sentiment: str, is_vip: bool) -> dict:
        context = (
            f"Message: {message}\nSentiment: {sentiment}\nVIP customer: {is_vip}"
        )
        raw = complete_or_none(self.system_prompt, context, json_mode=True)
        if raw:
            parsed = safe_json_parse(raw, default={})
            if parsed.get("priority") in PRIORITIES:
                return {
                    "priority": parsed["priority"],
                    "reasoning": parsed.get("reasoning", "LLM priority assessment"),
                    "mode": "llm",
                }

        return self._heuristic(message, sentiment, is_vip)

    def _heuristic(self, message: str, sentiment: str, is_vip: bool) -> dict:
        score = 0
        reasons = []

        if contains_any(message, HIGH_PRIORITY_KEYWORDS):
            score += 2
            reasons.append("business-critical keywords detected")
        if sentiment in ("Angry", "Frustrated"):
            score += 2
            reasons.append(f"sentiment is {sentiment}")
        elif sentiment == "Negative":
            score += 1
            reasons.append("negative sentiment")
        if is_vip:
            score += 1
            reasons.append("VIP customer")

        if score >= 3:
            priority = "High"
        elif score >= 1:
            priority = "Medium"
        else:
            priority = "Low"

        reasoning = "; ".join(reasons) if reasons else "no elevated risk signals found"
        return {"priority": priority, "reasoning": reasoning.capitalize(), "mode": "heuristic"}
