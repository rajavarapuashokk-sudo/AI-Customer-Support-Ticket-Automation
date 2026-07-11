import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st
from database.db import fetch_knowledge_base
from services.vector_db import retrieve

st.set_page_config(page_title="Knowledge Base", page_icon="📚", layout="wide")
st.title("📚 Knowledge Base — Retrieval Agent Search")

query = st.text_input("Search the knowledge base (simulates what the Knowledge Retrieval Agent sees)")

if query:
    results = retrieve(query, top_k=5)
    st.write(f"Found {len(results)} relevant article(s):")
    for r in results:
        with st.expander(f"{r['title']}  ·  relevance {r['score']}"):
            st.write(r["content"])
            st.caption(f"Category: {r['category']}")
else:
    st.subheader("All articles")
    for a in fetch_knowledge_base():
        with st.expander(f"{a['title']}  ({a['category']})"):
            st.write(a["content"])
