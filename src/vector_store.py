from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from .utils import ensure_dir, safe_str

DEFAULT_CHROMA_DIR = Path("data/processed/chroma")
COLLECTION_NAME = "feedback_records"


def _get_embedding_model():
    """Lazy-load sentence-transformers model. Returns (model, error)."""
    try:
        from sentence_transformers import SentenceTransformer  # type: ignore
    except Exception as e:
        return None, f"sentence-transformers not available: {e}"
    model_name = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    try:
        model = SentenceTransformer(model_name)
        return model, None
    except Exception as e:
        return None, f"Could not load embedding model '{model_name}': {e}"


def _get_chroma_collection(chroma_dir: str | Path = DEFAULT_CHROMA_DIR):
    try:
        import chromadb  # type: ignore
    except Exception as e:
        return None, f"chromadb not available: {e}"
    ensure_dir(chroma_dir)
    client = chromadb.PersistentClient(path=str(chroma_dir))
    collection = client.get_or_create_collection(name=COLLECTION_NAME)
    return collection, None


def index_records(records: list[dict[str, Any]], chroma_dir: str | Path = DEFAULT_CHROMA_DIR) -> dict[str, Any]:
    """Embed and upsert records into ChromaDB. Returns report."""
    collection, err = _get_chroma_collection(chroma_dir)
    if err:
        return {"indexed": 0, "status": "skipped", "error": err}
    model, err = _get_embedding_model()
    if err:
        return {"indexed": 0, "status": "skipped", "error": err}

    ids = []
    docs = []
    metas = []
    for r in records:
        rid = safe_str(r.get("record_id"))
        text = safe_str(r.get("cleaned_text")) or safe_str(r.get("original_text"))
        if not rid or not text:
            continue
        ids.append(rid)
        # Add small metadata context to the embedding text for better retrieval
        prefix_parts = [safe_str(r.get("source_platform")), safe_str(r.get("service_category")), safe_str(r.get("city"))]
        prefix = " | ".join([p for p in prefix_parts if p])
        docs.append((prefix + "\n" + text).strip() if prefix else text)
        metas.append({
            "record_id": rid,
            "source_platform": safe_str(r.get("source_platform")),
            "original_url": safe_str(r.get("original_url")),
            "service_category": safe_str(r.get("service_category")),
            "city": safe_str(r.get("city")),
            "primary_theme": safe_str(r.get("primary_theme")),
            "sentiment": safe_str(r.get("sentiment")),
        })

    if not ids:
        return {"indexed": 0, "status": "no_records", "error": ""}

    # Batch to avoid memory spikes
    batch_size = 64
    indexed = 0
    for i in range(0, len(ids), batch_size):
        b_ids = ids[i:i+batch_size]
        b_docs = docs[i:i+batch_size]
        b_metas = metas[i:i+batch_size]
        embeddings = model.encode(b_docs, show_progress_bar=False).tolist()
        collection.upsert(ids=b_ids, documents=b_docs, metadatas=b_metas, embeddings=embeddings)
        indexed += len(b_ids)

    return {"indexed": indexed, "status": "ok", "error": "", "collection": COLLECTION_NAME}


def semantic_search(query: str, n_results: int = 5, chroma_dir: str | Path = DEFAULT_CHROMA_DIR) -> dict[str, Any]:
    """Search indexed records. Returns matches with metadata and distances."""
    query = safe_str(query)
    if not query:
        return {"matches": [], "status": "error", "error": "Query is empty."}

    collection, err = _get_chroma_collection(chroma_dir)
    if err:
        return {"matches": [], "status": "skipped", "error": err}
    model, err = _get_embedding_model()
    if err:
        return {"matches": [], "status": "skipped", "error": err}

    try:
        count = collection.count()
    except Exception:
        count = 0
    if count == 0:
        return {"matches": [], "status": "empty_index", "error": "No records indexed yet. Build the index first."}

    q_emb = model.encode([query], show_progress_bar=False).tolist()
    res = collection.query(query_embeddings=q_emb, n_results=min(n_results, max(1, count)), include=["documents", "metadatas", "distances"])

    matches = []
    ids = (res.get("ids") or [[]])[0]
    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    dists = (res.get("distances") or [[]])[0]
    for i, rid in enumerate(ids):
        matches.append({
            "record_id": rid,
            "document": docs[i] if i < len(docs) else "",
            "metadata": metas[i] if i < len(metas) else {},
            "distance": dists[i] if i < len(dists) else None,
        })
    return {"matches": matches, "status": "ok", "error": "", "query": query}


def keyword_search(records: list[dict[str, Any]], query: str, n_results: int = 5) -> dict[str, Any]:
    """Simple keyword fallback when embeddings are unavailable."""
    q = safe_str(query).lower()
    if not q:
        return {"matches": [], "status": "error", "error": "Query is empty."}
    terms = [t for t in re_split_terms(q) if len(t) > 2]
    if not terms:
        terms = [q]
    scored = []
    for r in records:
        text = ((safe_str(r.get("cleaned_text")) or safe_str(r.get("original_text"))).lower())
        if not text:
            continue
        score = sum(text.count(t) for t in terms)
        if score > 0:
            scored.append((score, r))
    scored.sort(key=lambda x: x[0], reverse=True)
    matches = []
    for score, r in scored[:n_results]:
        matches.append({
            "record_id": safe_str(r.get("record_id")),
            "document": safe_str(r.get("cleaned_text")) or safe_str(r.get("original_text")),
            "metadata": {
                "record_id": safe_str(r.get("record_id")),
                "source_platform": safe_str(r.get("source_platform")),
                "original_url": safe_str(r.get("original_url")),
                "service_category": safe_str(r.get("service_category")),
                "city": safe_str(r.get("city")),
                "primary_theme": safe_str(r.get("primary_theme")),
                "sentiment": safe_str(r.get("sentiment")),
            },
            "distance": None,
            "keyword_score": score,
        })
    return {"matches": matches, "status": "ok_fallback", "error": "", "query": query}


def re_split_terms(q: str) -> list[str]:
    import re
    return [t for t in re.split(r"[^a-z0-9\u0900-\u097F]+", q.lower()) if t]

