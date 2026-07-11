"""
Coordinator Agent
------------------
Role: Workflow Orchestrator
Goal: Receive an incoming ticket, delegate work to specialist agents in the
      correct sequence, aggregate their outputs, and produce a single
      structured result (persisted to the database by the caller).
Backstory: The "team lead" agent — doesn't do specialist work itself, but
      knows exactly which agent to call, in what order, and how to combine
      their outputs into a final decision. Mirrors a CrewAI hierarchical
      process / LangGraph supervisor node.

Workflow (sequential, matches the project's architecture diagram):
  Ticket -> Classification -> Sentiment -> Priority -> Knowledge Retrieval
         -> Routing -> Response Generation -> Escalation check -> Result
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from agents.classification_agent import ClassificationAgent
from agents.sentiment_agent import SentimentAgent
from agents.priority_agent import PriorityAgent
from agents.knowledge_agent import KnowledgeAgent
from agents.routing_agent import RoutingAgent
from agents.response_agent import ResponseAgent
from agents.escalation_agent import EscalationAgent


class CoordinatorAgent:
    role = "Coordinator Agent"
    goal = "Orchestrate all specialist agents to fully process a support ticket."

    def __init__(self):
        self.classifier = ClassificationAgent()
        self.sentiment = SentimentAgent()
        self.priority = PriorityAgent()
        self.knowledge = KnowledgeAgent()
        self.router = RoutingAgent()
        self.responder = ResponseAgent()
        self.escalation = EscalationAgent()

    def process_ticket(self, customer_id: str, customer_name: str, subject: str,
                        message: str, is_vip: bool = False) -> dict:
        trace = []

        cls = self.classifier.run(subject, message)
        trace.append({"agent": "Classification Agent", "output": cls})

        sent = self.sentiment.run(message)
        trace.append({"agent": "Sentiment Agent", "output": sent})

        prio = self.priority.run(message, sent["sentiment"], is_vip)
        trace.append({"agent": "Priority Agent", "output": prio})

        kb = self.knowledge.run(subject, message, cls["category"])
        trace.append({"agent": "Knowledge Retrieval Agent", "output": kb})

        route = self.router.run(cls["category"])
        trace.append({"agent": "Routing Agent", "output": route})

        resp = self.responder.run(
            customer_name, subject, message, cls["category"],
            sent["sentiment"], prio["priority"], kb["articles"]
        )
        trace.append({"agent": "Response Generation Agent", "output": {"mode": resp["mode"]}})

        esc = self.escalation.run(message, cls["confidence"], sent["sentiment"], is_vip, prio["priority"])
        # Escalation agent OR sentiment agent's own recommendation can trigger escalation
        if sent.get("escalate_recommended") and not esc["escalated"]:
            esc["escalated"] = True
            esc["escalation_reason"] = "Sentiment Agent recommended escalation"
        trace.append({"agent": "Escalation Agent", "output": esc})

        return {
            "customer_id": customer_id,
            "customer_name": customer_name,
            "subject": subject,
            "message": message,
            "category": cls["category"],
            "confidence": cls["confidence"],
            "sentiment": sent["sentiment"],
            "priority": prio["priority"],
            "assigned_team": route["assigned_team"],
            "kb_articles": kb["articles"],
            "response_text": resp["response_text"],
            "escalated": esc["escalated"],
            "escalation_reason": esc["escalation_reason"],
            "status": "Escalated" if esc["escalated"] else "In Progress",
            "trace": trace,
        }
