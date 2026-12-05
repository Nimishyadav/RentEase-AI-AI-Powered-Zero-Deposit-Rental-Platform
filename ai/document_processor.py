"""Safe PDF extraction with page-level source tracking."""
def process_pdf(data: bytes) -> dict:
    if not data or not data.startswith(b"%PDF"):
        raise ValueError("The uploaded file is not a readable PDF.")
    try:
        import fitz
        with fitz.open(stream=data, filetype="pdf") as pdf:
            pages = [{"page": i + 1, "text": page.get_text("text").strip()} for i, page in enumerate(pdf)]
    except Exception as exc:
        raise ValueError("Could not read this PDF. It may be damaged, encrypted, or unsupported.") from exc
    if not pages: raise ValueError("The PDF contains no pages.")
    return {"page_count": len(pages), "pages": pages, "text": "\n".join(f"[Page {p['page']}]\n{p['text']}" for p in pages)}

def chunk_pages(pages: list[dict], chunk_size: int = 900, overlap: int = 120) -> list[dict]:
    chunks = []
    for page in pages:
        text = page["text"]; start = 0
        while start < len(text):
            end = min(len(text), start + chunk_size); chunks.append({"page": page["page"], "text": text[start:end]})
            if end == len(text): break
            start = max(start + 1, end - overlap)
    return chunks
