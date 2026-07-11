import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd
import plotly.express as px
from database.db import fetch_all_tickets
from agents.analytics_agent import AnalyticsAgent

st.set_page_config(page_title="Analytics", page_icon="📊", layout="wide")
st.title("📊 Support Analytics — Analytics Agent")

tickets = fetch_all_tickets()
if not tickets:
    st.info("No tickets yet — submit some from the **New Ticket** page to populate analytics.")
    st.stop()

summary = AnalyticsAgent().summarize(tickets)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Tickets", summary["total_tickets"])
c2.metric("Escalation Rate", f"{summary['escalation_rate']}%")
c3.metric("Automation Rate", f"{summary['automation_rate']}%")
c4.metric("SLA Compliance", f"{summary['sla_compliance_rate']}%" if summary["sla_compliance_rate"] is not None else "—")

st.divider()
df = pd.DataFrame(tickets)

colA, colB = st.columns(2)
with colA:
    st.subheader("Tickets by Category")
    if summary["by_category"]:
        fig = px.bar(x=list(summary["by_category"].keys()), y=list(summary["by_category"].values()),
                      labels={"x": "Category", "y": "Count"})
        st.plotly_chart(fig, use_container_width=True)

with colB:
    st.subheader("Tickets by Priority")
    if summary["by_priority"]:
        fig = px.pie(names=list(summary["by_priority"].keys()), values=list(summary["by_priority"].values()))
        st.plotly_chart(fig, use_container_width=True)

colC, colD = st.columns(2)
with colC:
    st.subheader("Tickets by Sentiment")
    if summary["by_sentiment"]:
        fig = px.bar(x=list(summary["by_sentiment"].keys()), y=list(summary["by_sentiment"].values()),
                      labels={"x": "Sentiment", "y": "Count"}, color=list(summary["by_sentiment"].keys()))
        st.plotly_chart(fig, use_container_width=True)

with colD:
    st.subheader("Tickets by Status")
    if summary["by_status"]:
        fig = px.pie(names=list(summary["by_status"].keys()), values=list(summary["by_status"].values()))
        st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Team Workload")
if "assigned_team" in df.columns:
    workload = df["assigned_team"].value_counts()
    fig = px.bar(x=workload.index, y=workload.values, labels={"x": "Team", "y": "Tickets Assigned"})
    st.plotly_chart(fig, use_container_width=True)
