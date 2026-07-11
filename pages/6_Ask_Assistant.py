import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st
from services.vector_db import retrieve
from services.llm_service import is_live, complete_or_none

st.set_page_config(page_title="Ask Assistant", page_icon="💬", layout="wide")
st.title("💬 Ask Assistant")
st.caption(
    "Ask a question in plain language and get an instant answer — grounded in the "
    "knowledge base, drafted the same way the Response Generation Agent would."
)

mode_label = "🟢 Live LLM mode" if is_live() else "🟡 Offline demo mode (rule-based / KB-grounded answer)"
st.info(mode_label)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for turn in st.session_state.chat_history:
    with st.chat_message(turn["role"]):
        st.write(turn["content"])

question = st.chat_input("Type your question here… e.g. 'How do I reset my password?'")

if question:
    st.session_state.chat_history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching the knowledge base…"):
            articles = retrieve(question, top_k=3)

        if articles:
            best = articles[0]
            answer = None

            if is_live():
                system_prompt = (
                    "You are a helpful, empathetic customer support assistant. "
                    "Answer the customer's question using ONLY the knowledge base "
                    "article provided. Be concise and friendly."
                )
                user_prompt = (
                    f"Customer question: {question}\n\n"
                    f"Knowledge base article - {best['title']}:\n{best['content']}"
                )
                answer = complete_or_none(system_prompt, user_prompt)

            if not answer:
                # Offline / fallback: build the answer directly from the top KB article
                answer = (
                    f"Here's what I found on **{best['title']}**:\n\n{best['content']}"
                )

            st.write(answer)

            with st.expander("📚 Sources used"):
                for a in articles:
                    st.markdown(f"- **{a['title']}** (relevance {a['score']}, category: {a['category']})")
        else:
            answer = (
                "I couldn't find anything relevant in the knowledge base for that. "
                "Could you rephrase your question, or submit it as a new ticket "
                "via the **New Ticket** page so a specialist agent can look into it?"
            )
            st.write(answer)

        st.session_state.chat_history.append({"role": "assistant", "content": answer})

st.divider()
if st.button("🗑️ Clear conversation"):
    st.session_state.chat_history = []
    st.rerun()
