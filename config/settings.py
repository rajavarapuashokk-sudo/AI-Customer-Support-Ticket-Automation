"""
Central configuration for the AI Customer Support Ticket Automation system.
Loads environment variables and exposes shared constants used across
agents, services, and the Streamlit UI.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# ---- LLM configuration -----------------------------------------------------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
LLM_ENABLED = bool(OPENAI_API_KEY)

# ---- Paths ------------------------------------------------------------------
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "database" / "tickets.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"
KB_PATH = DATA_DIR / "knowledge_base.json"
DEPT_MAP_PATH = DATA_DIR / "department_mapping.json"
SAMPLE_TICKETS_PATH = DATA_DIR / "sample_tickets.csv"
PROMPTS_DIR = BASE_DIR / "prompts"

# ---- Business rules -----------------------------------------------------
SLA_HOURS = {
    "High": int(os.getenv("SLA_HIGH_HOURS", 4)),
    "Medium": int(os.getenv("SLA_MEDIUM_HOURS", 24)),
    "Low": int(os.getenv("SLA_LOW_HOURS", 72)),
}

CATEGORIES = [
    "Billing", "Technical", "Refund", "Login", "Shipping",
    "Account", "Subscription", "Complaint", "General Inquiry",
]

PRIORITIES = ["High", "Medium", "Low"]

SENTIMENTS = ["Positive", "Neutral", "Negative", "Angry", "Frustrated"]

STATUSES = ["Open", "In Progress", "Escalated", "Resolved", "Closed"]

VIP_CUSTOMER_IDS = {"CUST-1001", "CUST-1002", "CUST-1010"}  # demo VIP list

# ---- Notifications & external ticketing integration ------------------------
# Simulated (no real SMTP/Jira/ServiceNow credentials needed) — swap the
# bodies of services/notification_service.py functions for real API calls
# to go to production.
MANAGER_EMAIL = os.getenv("MANAGER_EMAIL", "manager@example.com")
EXTERNAL_TICKETING_SYSTEM = os.getenv("EXTERNAL_TICKETING_SYSTEM", "Jira")  # "Jira" or "ServiceNow"
CRITICAL_PRIORITIES = {"High"}  # priorities that count as "Critical" for auto-escalation
