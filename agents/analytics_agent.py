"""
Analytics Agent
---------------
Role: Support Operations Analyst
Goal: Aggregate ticket data into actionable metrics: category breakdown,
      SLA compliance, resolution time, escalation rate, and automation rate.
Backstory: A data-driven operations analyst who turns raw ticket logs into
      dashboards leadership actually reads.
"""
import sys
from pathlib import Path
from datetime import datetime
from collections import Counter

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.settings import SLA_HOURS


class AnalyticsAgent:
    role = "Analytics Agent"
    goal = "Generate summary metrics and reports from ticket data."

    def summarize(self, tickets: list) -> dict:
        if not tickets:
            return {
                "total_tickets": 0, "by_category": {}, "by_priority": {},
                "by_status": {}, "by_sentiment": {}, "escalation_rate": 0,
                "automation_rate": 0, "avg_resolution_hours": None,
                "sla_compliance_rate": None,
            }

        total = len(tickets)
        by_category = Counter(t["category"] for t in tickets if t.get("category"))
        by_priority = Counter(t["priority"] for t in tickets if t.get("priority"))
        by_status = Counter(t["status"] for t in tickets if t.get("status"))
        by_sentiment = Counter(t["sentiment"] for t in tickets if t.get("sentiment"))

        escalated = sum(1 for t in tickets if t.get("escalated"))
        resolved = [t for t in tickets if t.get("status") in ("Resolved", "Closed") and t.get("resolved_date")]

        resolution_hours = []
        sla_met = 0
        for t in resolved:
            try:
                created = datetime.fromisoformat(t["created_date"])
                resolved_at = datetime.fromisoformat(t["resolved_date"])
                hours = (resolved_at - created).total_seconds() / 3600
                resolution_hours.append(hours)
                sla_limit = SLA_HOURS.get(t.get("priority", "Medium"), 24)
                if hours <= sla_limit:
                    sla_met += 1
            except Exception:
                continue

        avg_resolution = round(sum(resolution_hours) / len(resolution_hours), 2) if resolution_hours else None
        sla_rate = round(100 * sla_met / len(resolution_hours), 1) if resolution_hours else None

        return {
            "total_tickets": total,
            "by_category": dict(by_category),
            "by_priority": dict(by_priority),
            "by_status": dict(by_status),
            "by_sentiment": dict(by_sentiment),
            "escalation_rate": round(100 * escalated / total, 1),
            "automation_rate": round(100 * (total - escalated) / total, 1),
            "avg_resolution_hours": avg_resolution,
            "sla_compliance_rate": sla_rate,
        }
