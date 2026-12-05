"""Sentence Transformer embeddings when available."""
def embed_texts(texts: list[str]):
    try:
        from sentence_transformers import SentenceTransformer
        return SentenceTransformer("all-MiniLM-L6-v2", local_files_only=True).encode(texts, normalize_embeddings=True)
    except Exception:
        # Model weights may be absent or network access unavailable; retrieval has a keyword fallback.
        return None
