"""
Response Generation Agent
-------------------------
Role: Customer Communication Specialist
Goal: Draft a professional, empathetic, and context-aware reply, grounded
      in retrieved knowledge-base content where available.
Backstory: A senior support writer who tailors tone to customer sentiment
      while staying strictly within documented policy.
Tools: LLM (live) or templated response builder (offline fallback)
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from services.llm_service import complete_or_none, is_live
from config.settings import PROMPTS_DIR


class ResponseAgent:
    role = "Response Generation Agent"
    goal = "Generate a professional, empathetic, context-aware customer reply."

    def __init__(self):
        self.system_prompt = (PROMPTS_DIR / "response_prompt.txt").read_text()

    def run(self, customer_name: str, subject: str, message: str, category: str,
            sentiment: str, priority: str, kb_articles: list) -> dict:
        kb_context = "\n".join(f"- {a['title']}: {a['content']}" for a in kb_articles) or "No directly relevant KB article found."

        user_prompt = (
            f"Customer name: {customer_name}\n"
            f"Subject: {subject}\n"
            f"Message: {message}\n"
            f"Category: {category}\nSentiment: {sentiment}\nPriority: {priority}\n"
            f"Relevant knowledge base excerpts:\n{kb_context}"
        )

        raw = complete_or_none(self.system_prompt, user_prompt)
        if raw:
            return {"response_text": raw.strip(), "mode": "llm"}

        return self._template(customer_name, subject, category, sentiment, kb_articles)

    def _template(self, customer_name: str, subject: str, category: str,
                  sentiment: str, kb_articles: list) -> dict:
        opener = {
            "Angry": f"Dear {customer_name},\n\nI sincerely apologize for the frustration this has caused you.",
            "Frustrated": f"Dear {customer_name},\n\nI understand how frustrating this situation has been, and I'm here to help resolve it.",
            "Negative": f"Dear {customer_name},\n\nThank you for reaching out, and I'm sorry for the inconvenience.",
        }.get(sentiment, f"Dear {customer_name},\n\nThank you for contacting our support team.")

        if kb_articles:
            body = (
                f"\n\nRegarding your query about \"{subject}\": {kb_articles[0]['content']}"
            )
        else:
            body = (
                f"\n\nOur {category} team has received your ticket and is reviewing the details. "
                f"We will follow up with a full resolution shortly."
            )

        closer = "\n\nPlease let us know if you have any further questions.\n\nBest regards,\nCustomer Support Team"
        return {"response_text": opener + body + closer, "mode": "template"}
