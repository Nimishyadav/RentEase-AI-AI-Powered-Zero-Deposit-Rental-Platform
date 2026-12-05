import pytest
from ai.document_processor import process_pdf,chunk_pages
from ai.rag_pipeline import retrieve,answer_question

def test_invalid_pdf_handled():
    with pytest.raises(ValueError,match="not a readable PDF"): process_pdf(b"not a pdf")

def test_page_chunking():
    chunks=chunk_pages([{"page":3,"text":"The notice period is 60 days."}])
    assert chunks==[{"page":3,"text":"The notice period is 60 days."}]

def test_local_retrieval_page_reference_without_ai(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY","")
    text="[Page 2]\nThe notice period is sixty days before termination.\n[Page 3]\nThe monthly rent is ₹12,000."
    result=answer_question("What is the notice period?",text,"lease.pdf")
    assert result["sources"] and result["sources"][0]["page"]==2
    assert result["ai_generated"] is False
