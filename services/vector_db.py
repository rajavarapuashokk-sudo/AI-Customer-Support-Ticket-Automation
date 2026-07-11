"""
Lightweight knowledge-base retrieval service.

Uses TF-IDF + cosine similarity (scikit-learn) instead of a heavyweight
embedding model, so the Knowledge Retrieval Agent works fully offline with
no model downloads. Swap `_vectorizer` for a sentence-transformers /
FAISS / ChromaDB index in production — the retrieve() interface stays
the same.
"""
import sys
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

sys.path.append(str(Path(__file__).resolve().parent.parent))
from database.db import fetch_knowledge_base

_vectorizer = None
_matrix = None
_articles = None


def _build_index():
    global _vectorizer, _matrix, _articles
    _articles = fetch_knowledge_base()
    corpus = [f"{a['title']} {a['content']}" for a in _articles]
    _vectorizer = TfidfVectorizer(stop_words="english")
    _matrix = _vectorizer.fit_transform(corpus) if corpus else None


def retrieve(query: str, top_k: int = 3):
    """Return top_k most relevant KB articles with similarity scores."""
    global _vectorizer, _matrix, _articles
    if _vectorizer is None or _articles is None:
        _build_index()
    if not _articles or _matrix is None:
        return []

    query_vec = _vectorizer.transform([query])
    scores = cosine_similarity(query_vec, _matrix).flatten()
    ranked = sorted(zip(_articles, scores), key=lambda x: x[1], reverse=True)

    results = []
    for article, score in ranked[:top_k]:
        if score > 0:
            results.append({
                "title": article["title"],
                "content": article["content"],
                "category": article["category"],
                "score": round(float(score), 3),
            })
    return results


def refresh_index():
    """Call after knowledge_base table changes to rebuild the TF-IDF index."""
    _build_index()
