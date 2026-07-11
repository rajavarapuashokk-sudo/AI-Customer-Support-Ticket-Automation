"""
Unit tests for individual agents (offline / rule-based mode).
Run with: pytest tests/test_agents.py -v
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from agents.classification_agent import ClassificationAgent
from agents.sentiment_agent import SentimentAgent
from agents.priority_agent import PriorityAgent
from agents.routing_agent import RoutingAgent
from agents.escalation_agent import EscalationAgent
from agents.knowledge_agent import KnowledgeAgent
from config.settings import CATEGORIES, PRIORITIES, SENTIMENTS


def test_classification_returns_valid_category():
    agent = ClassificationAgent()
    result = agent.run("Cannot log in", "I forgot my password and can't log into my account.")
    assert result["category"] in CATEGORIES
    assert 0 <= result["confidence"] <= 1


def test_sentiment_detects_anger():
    agent = SentimentAgent()
    result = agent.run("This is absolutely unacceptable and outrageous, I am furious!")
    assert result["sentiment"] in SENTIMENTS
    assert result["sentiment"] == "Angry"
    assert result["escalate_recommended"] is True


def test_sentiment_detects_positive():
    agent = SentimentAgent()
    result = agent.run("Thank you so much, your team is awesome!")
    assert result["sentiment"] == "Positive"


def test_priority_high_for_vip_angry():
    agent = PriorityAgent()
    result = agent.run("I need this fixed immediately, this is urgent.", "Angry", is_vip=True)
    assert result["priority"] in PRIORITIES
    assert result["priority"] == "High"


def test_routing_maps_known_category():
    agent = RoutingAgent()
    result = agent.run("Billing")
    assert result["assigned_team"] == "Billing Team"


def test_routing_defaults_for_unknown_category():
    agent = RoutingAgent()
    result = agent.run("Not-A-Real-Category")
    assert result["assigned_team"] == "Customer Success"


def test_escalation_triggers_on_low_confidence():
    agent = EscalationAgent()
    result = agent.run("Some message", confidence=0.3, sentiment="Neutral", is_vip=False, priority="Low")
    assert result["escalated"] is True


def test_escalation_no_trigger_on_calm_high_confidence():
    agent = EscalationAgent()
    result = agent.run("Just a general question, thanks!", confidence=0.9, sentiment="Positive",
                        is_vip=False, priority="Low")
    assert result["escalated"] is False


def test_knowledge_agent_returns_articles(tmp_path, monkeypatch):
    # Uses the live seeded DB via services.vector_db
    agent = KnowledgeAgent()
    result = agent.run("Password reset", "I forgot my password", "Login")
    assert "articles" in result
