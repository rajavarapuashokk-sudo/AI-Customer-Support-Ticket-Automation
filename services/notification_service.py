"""
Notification Service
---------------------
Simulates the "last mile" of the support workflow:
  - Emailing the drafted response to the customer
  - Auto-creating a ticket in an external system (Jira / ServiceNow) when a
    ticket is Critical (High priority or escalated)
  - Notifying the on-call manager for critical/escalated tickets

No real credentials are required — every function returns a structured dict
describing exactly what WOULD be sent/created, and everything is logged to
analytics_log via crew/pipeline.py. To go to production, replace the body of
each function below with a real SMTP / Jira REST API / ServiceNow REST API
call. The function signatures (inputs/outputs) can stay the same, so nothing
else in the app needs to change.
"""
import sys
import uuid
from pathlib import Path
from datetime import datetime

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.settings import MANAGER_EMAIL, EXTERNAL_TICKETING_SYSTEM, CRITICAL_PRIORITIES


def is_critical(priority: str, escalated: bool) -> bool:
    """A ticket is Critical if it's High priority OR the Escalation Agent flagged it."""
    return priority in CRITICAL_PRIORITIES or bool(escalated)


def send_customer_email(customer_name: str, customer_email: str, subject: str, response_text: str) -> dict:
    """Simulate emailing the drafted response to the customer."""
    return {
        "type": "Customer Email",
        "to": customer_email or "unknown@example.com",
        "subject": f"Re: {subject}",
        "status": "sent",
        "sent_at": datetime.now().isoformat(timespec="seconds"),
        "preview": (response_text[:150] + "...") if len(response_text) > 150 else response_text,
    }


def create_external_ticket(ticket_id: str, subject: str, category: str, priority: str) -> dict:
    """Simulate auto-creating a linked ticket in Jira / ServiceNow for critical issues."""
    prefix = "JIRA" if EXTERNAL_TICKETING_SYSTEM.lower() == "jira" else "SNOW"
    external_id = f"{prefix}-{uuid.uuid4().hex[:6].upper()}"
    return {
        "type": "External Ticket",
        "system": EXTERNAL_TICKETING_SYSTEM,
        "external_ticket_id": external_id,
        "linked_internal_ticket": ticket_id,
        "summary": subject,
        "category": category,
        "priority": priority,
        "status": "created",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }


def notify_manager(ticket_id: str, priority: str, category: str, escalation_reason: str) -> dict:
    """Simulate alerting the on-call manager for a critical/escalated ticket."""
    reason = escalation_reason or f"{priority} priority ticket requires review"
    return {
        "type": "Manager Notification",
        "to": MANAGER_EMAIL,
        "ticket_id": ticket_id,
        "message": f"Ticket {ticket_id} ({category}, priority: {priority}) needs your attention. Reason: {reason}.",
        "status": "sent",
        "sent_at": datetime.now().isoformat(timespec="seconds"),
    }
