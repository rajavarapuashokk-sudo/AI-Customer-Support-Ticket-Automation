"""
Knowledge Retrieval Agent
-------------------------
Role: Internal Knowledge Researcher
Goal: Retrieve the most relevant knowledge-base articles for a ticket so
      the Response Agent can ground its reply in real policy/documentation.
Backstory: Maintains and searches the internal FAQ/documentation corpus,
      similar to a RAG retriever in a production support stack.
Tools: TF-IDF vector search (services/vector_db.py) — swappable for
      FAISS/ChromaDB + sentence-transformers embeddings in production.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from services.vector_db import retrieve


class KnowledgeAgent:
    role = "Knowledge Retrieval Agent"
    goal = "Find the most relevant knowledge-base articles for this ticket."

    def run(self, subject: str, message: str, category: str = "", top_k: int = 2) -> dict:
        query = f"{subject} {message} {category}".strip()
        articles = retrieve(query, top_k=top_k)
        return {
            "articles": articles,
            "reasoning": f"Retrieved {len(articles)} relevant article(s) via TF-IDF similarity search.",
        }
