"""
Integration test for the full multi-agent pipeline (Coordinator Agent -> DB).
Run with: pytest tests/test_pipeline.py -v
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from database.db import init_db, fetch_ticket
from crew.pipeline import run_pipeline


def test_full_pipeline_creates_and_persists_ticket():
    init_db(seed=True)
    result = run_pipeline(
        customer_id="CUST-2001",
        customer_name="Test Customer",
        subject="Cannot access my account",
        message="I have been trying to log in for hours and nothing works, this is very frustrating.",
    )

    assert "ticket_id" in result
    assert result["category"] is not None
    assert result["priority"] in ("High", "Medium", "Low")
    assert result["assigned_team"] is not None
    assert result["response_text"]

    stored = fetch_ticket(result["ticket_id"])
    assert stored is not None
    assert stored["category"] == result["category"]


def test_vip_angry_ticket_triggers_high_priority_and_possible_escalation():
    init_db(seed=True)
    result = run_pipeline(
        customer_id="CUST-1001",  # VIP in demo config
        customer_name="VIP Customer",
        subject="Duplicate charge - unacceptable",
        message="I was charged twice, this is unacceptable and I am furious. Fix this immediately.",
    )
    assert result["priority"] == "High"
