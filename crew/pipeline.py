"""
Pipeline entrypoint used by the Streamlit UI.

This module wires the CoordinatorAgent to the database layer: it runs the
full multi-agent workflow for a new ticket, persists the result, logs each
agent's decision to analytics_log, and returns the complete result dict.

NOTE ON CrewAI/LangGraph: the CoordinatorAgent already implements the same
sequential hand-off pattern CrewAI's `Process.sequential` or a LangGraph
`StateGraph` would express declaratively. To swap in real CrewAI, wrap each
agents/*.py class's `run()` method as a CrewAI `Tool`, wrap this file's
`run_pipeline()` body as a `Crew(agents=[...], tasks=[...], process=Process.sequential)`,
and call `.kickoff()` in place of `process_ticket()`. The DB/UI layers do not
need to change.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from agents.coordinator_agent import CoordinatorAgent
from database.db import insert_ticket, insert_response, log_event, next_ticket_id, get_connection, fetch_customer
from services.notification_service import (
    send_customer_email, create_external_ticket, notify_manager, is_critical,
)
from config.settings import VIP_CUSTOMER_IDS

_coordinator = CoordinatorAgent()


def run_pipeline(customer_id: str, customer_name: str, subject: str, message: str) -> dict:
    is_vip = customer_id in VIP_CUSTOMER_IDS

    result = _coordinator.process_ticket(customer_id, customer_name, subject, message, is_vip)

    ticket_id = next_ticket_id()
    kb_titles = ", ".join(a["title"] for a in result["kb_articles"]) or None

    insert_ticket({
        "ticket_id": ticket_id,
        "customer_id": customer_id,
        "subject": subject,
        "message": message,
        "category": result["category"],
        "priority": result["priority"],
        "sentiment": result["sentiment"],
        "status": result["status"],
        "assigned_team": result["assigned_team"],
        "confidence": result["confidence"],
        "escalated": int(result["escalated"]),
        "escalation_reason": result["escalation_reason"],
        "kb_reference": kb_titles,
        "created_date": _now(),
        "updated_date": _now(),
    })

    insert_response(ticket_id, "Email", result["response_text"])

    for step in result["trace"]:
        log_event(ticket_id, step["agent"], str(step["output"]))
    log_event(ticket_id, "Coordinator Agent", "Pipeline completed and ticket persisted.")

    # ---- Auto Email / Notification -----------------------------------
    notifications = []
    customer = fetch_customer(customer_id)
    customer_email = customer["email"] if customer else None

    email_result = send_customer_email(customer_name, customer_email, subject, result["response_text"])
    log_event(ticket_id, "Notification Service", f"Customer email sent to {email_result['to']}")
    notifications.append(email_result)

    # ---- If Critical: auto-create external ticket + notify manager ----
    if is_critical(result["priority"], result["escalated"]):
        ext_ticket = create_external_ticket(ticket_id, subject, result["category"], result["priority"])
        log_event(
            ticket_id, "External Ticketing",
            f"{ext_ticket['system']} ticket {ext_ticket['external_ticket_id']} auto-created "
            f"(linked to {ticket_id})",
        )
        notifications.append(ext_ticket)

        manager_alert = notify_manager(
            ticket_id, result["priority"], result["category"], result["escalation_reason"]
        )
        log_event(ticket_id, "Manager Notification", manager_alert["message"])
        notifications.append(manager_alert)

    result["notifications"] = notifications
    result["ticket_id"] = ticket_id
    return result


def _now():
    from datetime import datetime
    return datetime.now().isoformat(timespec="seconds")
