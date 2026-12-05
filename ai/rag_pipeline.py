"""FAISS-backed agreement retrieval and local policy-grounded assistant."""
import re
from pathlib import Path
from .document_processor import chunk_pages
from .embeddings import embed_texts
from .llm_service import answer_grounded, is_ai_available

def _chunks(text: str) -> list[dict]:
    markers = list(re.finditer(r"\[Page (\d+)\]\s*", text))
    if not markers: return [{"page": 1, "text": text[i:i+900]} for i in range(0, len(text), 780)]
    output = []
    for i, match in enumerate(markers):
        end = markers[i+1].start() if i+1 < len(markers) else len(text)
        output.extend(chunk_pages([{"page": int(match.group(1)), "text": text[match.end():end].strip()}]))
    return output

def retrieve(question: str, text: str, top_k: int = 4) -> list[dict]:
    chunks = _chunks(text)
    if not chunks: return []
    vectors = embed_texts([c["text"] for c in chunks])
    if vectors is not None:
        try:
            import faiss, numpy as np
            matrix = np.asarray(vectors, dtype="float32"); index = faiss.IndexFlatIP(matrix.shape[1]); index.add(matrix)
            query = np.asarray(embed_texts([question]), dtype="float32"); _, ids = index.search(query, min(top_k, len(chunks)))
            return [chunks[i] for i in ids[0] if i >= 0]
        except ImportError: pass
    terms = set(re.findall(r"[a-z]{3,}", question.lower()))
    ranked = sorted(chunks, key=lambda c: sum(t in c["text"].lower() for t in terms), reverse=True)
    return [c for c in ranked[:top_k] if any(t in c["text"].lower() for t in terms)]

def answer_question(question: str, text: str, source_name: str = "uploaded agreement") -> dict:
    relevant = retrieve(question, text)
    if not relevant: return {"answer": "I could not find information relevant to that question in this document.", "sources": [], "ai_generated": False}
    context = "\n\n".join(f"[Page {c['page']}] {c['text']}" for c in relevant)
    if is_ai_available():
        try: return {"answer": answer_grounded(question, context), "sources": [{"document": source_name, "page": c["page"]} for c in relevant], "ai_generated": True}
        except RuntimeError: pass
    return {"answer": "Relevant agreement text was found, but a grounded AI explanation requires GROQ_API_KEY. Retrieved excerpt:\n\n" + context, "sources": [{"document": source_name, "page": c["page"]} for c in relevant], "ai_generated": False}

def answer_policy_question(question: str) -> dict:
    root = Path(__file__).resolve().parents[1] / "data" / "knowledge_base"
    text = "\n\n".join(p.read_text(encoding="utf-8") for p in root.glob("*.md"))
    result = answer_question(question, text, "RentEase sample policies")
    if not result["sources"]: result["answer"] = "I could not find that information in the RentEase sample policy documents. This prototype does not establish legal rights or financial guarantees."
    return result
