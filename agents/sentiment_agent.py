"""
Sentiment Analysis Agent
------------------------
Role: Customer Emotion Analyst
Goal: Detect the customer's emotional tone (Positive/Neutral/Negative/
      Angry/Frustrated) and flag whether escalation is warranted.
Backstory: Trained on thousands of support conversations, specializing in
      picking up on frustration and anger before they turn into churn.
Tools: LLM (live) or keyword heuristic (offline fallback)
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from services.llm_service import complete_or_none, safe_json_parse
from config.settings import SENTIMENTS, PROMPTS_DIR
from utils.constants import ANGRY_KEYWORDS, FRUSTRATED_KEYWORDS, NEGATIVE_KEYWORDS, POSITIVE_KEYWORDS
from utils.helpers import contains_any, count_matches


class SentimentAgent:
    role = "Sentiment Analysis Agent"
    goal = "Detect customer sentiment and recommend escalation when needed."

    def __init__(self):
        self.system_prompt = (PROMPTS_DIR / "sentiment_prompt.txt").read_text()

    def run(self, message: str) -> dict:
        raw = complete_or_none(self.system_prompt, message, json_mode=True)
        if raw:
            parsed = safe_json_parse(raw, default={})
            if parsed.get("sentiment") in SENTIMENTS:
                return {
                    "sentiment": parsed["sentiment"],
                    "escalate_recommended": bool(parsed.get("escalate_recommended", False)),
                    "reasoning": parsed.get("reasoning", "LLM sentiment analysis"),
                    "mode": "llm",
                }

        return self._heuristic(message)

    def _heuristic(self, message: str) -> dict:
        if contains_any(message, ANGRY_KEYWORDS) or count_matches(message, FRUSTRATED_KEYWORDS) >= 2:
            return {"sentiment": "Angry", "escalate_recommended": True,
                    "reasoning": "Strong anger indicators detected in message.", "mode": "heuristic"}
        if contains_any(message, FRUSTRATED_KEYWORDS):
            return {"sentiment": "Frustrated", "escalate_recommended": True,
                    "reasoning": "Repeated-issue / frustration language detected.", "mode": "heuristic"}
        if contains_any(message, NEGATIVE_KEYWORDS):
            return {"sentiment": "Negative", "escalate_recommended": False,
                    "reasoning": "Negative language detected but not extreme.", "mode": "heuristic"}
        if contains_any(message, POSITIVE_KEYWORDS):
            return {"sentiment": "Positive", "escalate_recommended": False,
                    "reasoning": "Positive language detected.", "mode": "heuristic"}
        return {"sentiment": "Neutral", "escalate_recommended": False,
                "reasoning": "No strong emotional signal detected.", "mode": "heuristic"}
