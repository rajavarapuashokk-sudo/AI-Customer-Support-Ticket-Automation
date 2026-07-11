"""
Escalation Agent
----------------
Role: Escalation Gatekeeper
Goal: Decide whether a ticket needs human escalation based on confidence,
      sentiment, repeated-contact language, VIP status, or security keywords.
Backstory: Sits at the end of the pipeline as a safety net, ensuring no
      high-risk ticket is auto-closed without human review.
Decision criteria (escalate if ANY true):
      - Classification confidence < 0.5
      - Sentiment is Angry
      - Escalation-trigger keywords present (e.g. "third time", "legal action")
      - VIP customer AND priority is High
      - Security-related keywords present
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from utils.constants import ESCALATION_KEYWORDS
from utils.helpers import contains_any


class EscalationAgent:
    role = "Escalation Agent"
    goal = "Determine if a ticket requires escalation to a human agent."

    def run(self, message: str, confidence: float, sentiment: str,
             is_vip: bool, priority: str) -> dict:
        reasons = []

        if confidence < 0.5:
            reasons.append("low classification confidence")
        if sentiment == "Angry":
            reasons.append("customer sentiment is Angry")
        if contains_any(message, ESCALATION_KEYWORDS):
            reasons.append("repeated-contact or legal-risk language detected")
        if is_vip and priority == "High":
            reasons.append("VIP customer with High priority ticket")
        if "security" in message.lower() or "hacked" in message.lower() or "fraud" in message.lower():
            reasons.append("security-related keywords detected")

        escalate = len(reasons) > 0
        return {
            "escalated": escalate,
            "escalation_reason": "; ".join(reasons) if escalate else None,
        }
