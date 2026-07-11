"""
Ticket Classification Agent
----------------------------
Role: Support Ticket Classifier
Goal: Assign the single most accurate category to an incoming ticket so it
      can be routed and prioritized correctly.
Backstory: A senior support analyst with years of experience triaging
      thousands of tickets across billing, technical, and account domains.
Tools: LLM (live) or keyword-frequency heuristic (offline fallback)
Memory: None (stateless per ticket) — category feeds forward into shared
      ticket state used by downstream agents.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from services.llm_service import complete_or_none, safe_json_parse, is_live
from config.settings import CATEGORIES, PROMPTS_DIR
from utils.constants import CATEGORY_KEYWORDS
from utils.helpers import count_matches


class ClassificationAgent:
    role = "Ticket Classification Agent"
    goal = "Classify incoming tickets into the correct support category."

    def __init__(self):
        self.system_prompt = (PROMPTS_DIR / "classify_prompt.txt").read_text()

    def run(self, subject: str, message: str) -> dict:
        text = f"Subject: {subject}\nMessage: {message}"

        raw = complete_or_none(self.system_prompt, text, json_mode=True)
        if raw:
            parsed = safe_json_parse(raw, default={})
            if parsed.get("category") in CATEGORIES:
                return {
                    "category": parsed["category"],
                    "confidence": float(parsed.get("confidence", 0.75)),
                    "reasoning": parsed.get("reasoning", "LLM classification"),
                    "mode": "llm",
                }

        return self._heuristic(text)

    def _heuristic(self, text: str) -> dict:
        scores = {cat: count_matches(text, kws) for cat, kws in CATEGORY_KEYWORDS.items()}
        best_cat = max(scores, key=scores.get)
        best_score = scores[best_cat]

        if best_score == 0:
            return {
                "category": "General Inquiry",
                "confidence": 0.4,
                "reasoning": "No strong keyword signal found; defaulted to General Inquiry.",
                "mode": "heuristic",
            }

        confidence = min(0.5 + 0.15 * best_score, 0.95)
        return {
            "category": best_cat,
            "confidence": round(confidence, 2),
            "reasoning": f"Matched {best_score} keyword(s) associated with '{best_cat}'.",
            "mode": "heuristic",
        }
