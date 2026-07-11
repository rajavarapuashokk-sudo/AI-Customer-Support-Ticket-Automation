import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st
from crew.pipeline import run_pipeline
from config.settings import VIP_CUSTOMER_IDS

st.set_page_config(page_title="New Ticket", page_icon="📝", layout="wide")
st.title("📝 Submit a New Support Ticket")

with st.form("new_ticket_form"):
    col1, col2 = st.columns(2)
    with col1:
        customer_id = st.text_input("Customer ID", value="CUST-2001",
                                      help="Try CUST-1001 or CUST-1002 to see VIP handling in action.")
        customer_name = st.text_input("Customer Name", value="Priya Singh")
    with col2:
        subject = st.text_input("Subject", value="Cannot log into my account")
    message = st.text_area(
        "Message", height=150,
        value="I have tried resetting my password three times and I still cannot log in. "
              "This is extremely frustrating, I need access today for an important meeting."
    )
    submitted = st.form_submit_button("🚀 Submit Ticket & Run Agent Pipeline", use_container_width=True)

if submitted:
    if not (customer_id and customer_name and subject and message):
        st.error("Please fill in all fields.")
    else:
        with st.spinner("Coordinator Agent is delegating to specialist agents..."):
            result = run_pipeline(customer_id, customer_name, subject, message)

        st.success(f"Ticket **{result['ticket_id']}** processed successfully!")

        if customer_id in VIP_CUSTOMER_IDS:
            st.markdown("⭐ **VIP customer detected** — priority handling applied.")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Category", result["category"])
        m2.metric("Priority", result["priority"])
        m3.metric("Sentiment", result["sentiment"])
        m4.metric("Assigned Team", result["assigned_team"])

        if result["escalated"]:
            st.error(f"🚨 **Escalated** — {result['escalation_reason']}")
        else:
            st.success("✅ No escalation needed — handled within standard workflow.")

        st.subheader("📚 Retrieved Knowledge Base Articles")
        if result["kb_articles"]:
            for a in result["kb_articles"]:
                with st.expander(f"{a['title']}  (relevance: {a['score']})"):
                    st.write(a["content"])
        else:
            st.write("No closely matching articles found.")

        st.subheader("✉️ Generated Response")
        st.text_area("Draft reply", value=result["response_text"], height=220)

        st.subheader("🔔 Notifications & Integrations")
        st.caption("Auto email, external ticketing (Jira/ServiceNow), and manager alerts triggered by this ticket.")
        for n in result.get("notifications", []):
            if n["type"] == "Customer Email":
                st.success(f"✉️ Email sent to **{n['to']}** — subject: \"{n['subject']}\"")
            elif n["type"] == "External Ticket":
                st.warning(
                    f"🚨 Critical ticket — auto-created **{n['system']}** ticket "
                    f"`{n['external_ticket_id']}` (linked to {n['linked_internal_ticket']})"
                )
            elif n["type"] == "Manager Notification":
                st.error(f"👤 Manager notified ({n['to']}): {n['message']}")

        st.subheader("🔍 Agent Execution Trace")
        st.caption("Step-by-step reasoning from each agent in the pipeline (Coordinator → Classification → "
                    "Sentiment → Priority → Knowledge Retrieval → Routing → Response → Escalation).")
        for step in result["trace"]:
            with st.expander(step["agent"]):
                st.json(step["output"])
