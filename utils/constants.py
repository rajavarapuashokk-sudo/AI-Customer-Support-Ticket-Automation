"""Keyword banks used by offline heuristic agents (rule-based fallback mode)."""

CATEGORY_KEYWORDS = {
    "Billing": ["invoice", "charge", "billed", "bill", "payment", "price", "cost"],
    "Refund": ["refund", "money back", "reimburse", "duplicate charge"],
    "Technical": ["crash", "bug", "error", "not working", "broken", "glitch", "app", "load"],
    "Login": ["log in", "login", "password", "sign in", "locked out", "authentication"],
    "Shipping": ["shipment", "delivery", "package", "tracking", "arrived", "shipped", "courier"],
    "Account": ["account details", "profile", "update my", "email address", "phone number"],
    "Subscription": ["subscription", "plan", "upgrade", "downgrade", "renew", "cancel plan"],
    "Complaint": ["complain", "unacceptable", "terrible", "worst", "disappointed", "angry"],
}

ANGRY_KEYWORDS = ["furious", "angry", "unacceptable", "terrible", "worst", "outraged", "ridiculous"]
FRUSTRATED_KEYWORDS = ["frustrated", "frustrating", "annoyed", "fed up", "again and again", "three times", "multiple times"]
NEGATIVE_KEYWORDS = ["not happy", "disappointed", "issue", "problem", "not working", "delay"]
POSITIVE_KEYWORDS = ["thank you", "thanks", "great", "awesome", "appreciate", "love"]

HIGH_PRIORITY_KEYWORDS = ["urgent", "immediately", "security", "hacked", "fraud", "duplicate charge", "cannot access", "asap"]

ESCALATION_KEYWORDS = ["cancel my subscription", "lawyer", "legal action", "third time", "multiple times", "unacceptable"]
