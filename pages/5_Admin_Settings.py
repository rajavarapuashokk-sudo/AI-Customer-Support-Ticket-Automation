import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st
from config.settings import OPENAI_MODEL, SLA_HOURS, VIP_CUSTOMER_IDS, DB_PATH, CATEGORIES
from services.llm_service import is_live
from database.db import fetch_all_tickets

st.set_page_config(page_title="Admin Settings", page_icon="⚙️", layout="wide")
st.title("⚙️ Admin Settings & System Status")

st.subheader("LLM Configuration")
if is_live():
    st.success(f"Live mode active — using model `{OPENAI_MODEL}`")
else:
    st.warning(
        "Offline / rule-based demo mode. To enable live LLM reasoning, "
        "copy `.env.example` to `.env` and set `OPENAI_API_KEY`."
    )

st.subheader("SLA Thresholds (hours)")
st.json(SLA_HOURS)

st.subheader("VIP Customer List (demo)")
st.write(", ".join(sorted(VIP_CUSTOMER_IDS)))

st.subheader("Supported Ticket Categories")
st.write(", ".join(CATEGORIES))

st.subheader("Database")
st.code(str(DB_PATH))
st.write(f"Total tickets stored: **{len(fetch_all_tickets())}**")

st.subheader("Load Sample Tickets")
st.caption("Run the sample dataset through the full agent pipeline to populate demo data.")
if st.button("▶️ Ingest sample_tickets.csv"):
    import pandas as pd
    from crew.pipeline import run_pipeline
    from config.settings import SAMPLE_TICKETS_PATH

    sample_df = pd.read_csv(SAMPLE_TICKETS_PATH)
    progress = st.progress(0)
    for i, row in sample_df.iterrows():
        run_pipeline(row["customer_id"], row["customer_id"], row["subject"], row["message"])
        progress.progress((i + 1) / len(sample_df))
    st.success(f"Ingested {len(sample_df)} sample tickets. Check the Analytics page!")
