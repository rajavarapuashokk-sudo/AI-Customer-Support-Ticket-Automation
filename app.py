import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

import streamlit as st
from database.db import init_db, fetch_all_tickets
from agents.analytics_agent import AnalyticsAgent
from services.llm_service import is_live

st.set_page_config(page_title="AI Customer Support Automation", page_icon="🎧", layout="wide")

init_db(seed=True)

st.title("🎧 AI Customer Support Ticket Automation")
st.caption("Multi-agent Agentic AI system — Coordinator, Classification, Sentiment, Priority, "
           "Knowledge Retrieval, Routing, Response Generation, Escalation & Analytics agents.")

mode_label = "🟢 Live LLM mode (OpenAI API connected)" if is_live() else "🟡 Offline demo mode (rule-based agents — add OPENAI_API_KEY in .env for live LLM reasoning)"
st.info(mode_label)

tickets = fetch_all_tickets()
analytics = AnalyticsAgent().summarize(tickets)

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Tickets", analytics["total_tickets"])
col2.metric("Escalation Rate", f"{analytics['escalation_rate']}%")
col3.metric("Automation Rate", f"{analytics['automation_rate']}%")
col4.metric("Avg. Resolution (hrs)", analytics["avg_resolution_hours"] or "—")
col5.metric("SLA Compliance", f"{analytics['sla_compliance_rate']}%" if analytics["sla_compliance_rate"] is not None else "—")

st.divider()
st.markdown(
    """
    ### 👋 Get started
    Use the sidebar to navigate:
    - **New Ticket** — submit a ticket and watch every agent process it live, step by step
    - **Ticket Status** — browse and update all tickets
    - **Analytics** — category, priority, sentiment & SLA dashboards
    - **Knowledge Base** — view / search the articles agents retrieve from
    - **Admin Settings** — system + LLM configuration status
    """
)

if tickets:
    st.subheader("Recent tickets")
    import pandas as pd
    df = pd.DataFrame(tickets)[["ticket_id", "customer_id", "subject", "category", "priority",
                                  "sentiment", "status", "assigned_team", "escalated", "created_date"]]
    st.dataframe(df.head(10), use_container_width=True, hide_index=True)
