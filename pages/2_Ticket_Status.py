import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd
from database.db import fetch_all_tickets, fetch_ticket, update_ticket_status, get_connection
from config.settings import STATUSES

st.set_page_config(page_title="Ticket Status", page_icon="📋", layout="wide")
st.title("📋 Ticket Status & Management")

tickets = fetch_all_tickets()

if not tickets:
    st.info("No tickets yet — submit one from the **New Ticket** page.")
    st.stop()

df = pd.DataFrame(tickets)

col1, col2, col3 = st.columns(3)
with col1:
    status_filter = st.multiselect("Filter by status", options=STATUSES, default=[])
with col2:
    category_filter = st.multiselect("Filter by category", options=sorted(df["category"].dropna().unique()))
with col3:
    priority_filter = st.multiselect("Filter by priority", options=["High", "Medium", "Low"])

filtered = df.copy()
if status_filter:
    filtered = filtered[filtered["status"].isin(status_filter)]
if category_filter:
    filtered = filtered[filtered["category"].isin(category_filter)]
if priority_filter:
    filtered = filtered[filtered["priority"].isin(priority_filter)]

st.dataframe(
    filtered[["ticket_id", "customer_id", "subject", "category", "priority", "sentiment",
              "status", "assigned_team", "escalated", "created_date"]],
    use_container_width=True, hide_index=True,
)

st.divider()
st.subheader("Update a ticket")

ticket_ids = df["ticket_id"].tolist()
selected = st.selectbox("Select ticket ID", options=ticket_ids)

if selected:
    t = fetch_ticket(selected)
    conn = get_connection()
    response_rows = conn.execute(
        "SELECT * FROM responses WHERE ticket_id = ? ORDER BY created_at DESC", (selected,)
    ).fetchall()
    conn.close()

    c1, c2 = st.columns([2, 1])
    with c1:
        st.write(f"**Subject:** {t['subject']}")
        st.write(f"**Message:** {t['message']}")
        if response_rows:
            st.write("**Latest generated response:**")
            st.text_area("", value=response_rows[0]["generated_text"], height=180, label_visibility="collapsed")
    with c2:
        st.write(f"**Category:** {t['category']}")
        st.write(f"**Priority:** {t['priority']}")
        st.write(f"**Sentiment:** {t['sentiment']}")
        st.write(f"**Team:** {t['assigned_team']}")
        st.write(f"**Confidence:** {t['confidence']}")
        if t["escalated"]:
            st.error(f"Escalated: {t['escalation_reason']}")

        new_status = st.selectbox("Change status", options=STATUSES,
                                    index=STATUSES.index(t["status"]) if t["status"] in STATUSES else 0)
        if st.button("Update status", use_container_width=True):
            update_ticket_status(selected, new_status)
            st.success(f"Ticket {selected} updated to '{new_status}'.")
            st.rerun()
