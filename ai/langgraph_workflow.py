"""Explainable question -> retrieval -> validation -> answer LangGraph workflow."""
from typing import TypedDict
from .rag_pipeline import retrieve
from .llm_service import is_ai_available, answer_grounded

class AgreementState(TypedDict, total=False):
    question: str
    document_text: str
    chunks: list[dict]
    context: str
    answer: str
    sources: list[dict]

def process_question(state: AgreementState): return {"question": state["question"].strip()}
def retrieve_documents(state: AgreementState): return {"chunks": retrieve(state["question"], state["document_text"])}
def validate_context(state: AgreementState):
    chunks = state.get("chunks", [])
    return {"context": "\n\n".join(f"[Page {c['page']}] {c['text']}" for c in chunks), "sources": [{"page": c["page"]} for c in chunks]}
def generate_answer(state: AgreementState):
    context = state.get("context", "")
    if not context: answer = "The requested information was not found in the uploaded agreement."
    elif is_ai_available():
        try: answer = answer_grounded(state["question"], context)
        except RuntimeError: answer = "Relevant agreement text was found, but live AI requires GROQ_API_KEY.\n\n" + context
    else: answer = "Relevant agreement text was found. Live AI explanation requires GROQ_API_KEY.\n\n" + context
    return {"answer": answer}

def build_workflow():
    try:
        from langgraph.graph import END, START, StateGraph
        graph = StateGraph(AgreementState)
        for name, fn in [("question_processing", process_question), ("document_retrieval", retrieve_documents), ("context_validation", validate_context), ("answer_generation", generate_answer)]: graph.add_node(name, fn)
        graph.add_edge(START, "question_processing"); graph.add_edge("question_processing", "document_retrieval"); graph.add_edge("document_retrieval", "context_validation"); graph.add_edge("context_validation", "answer_generation"); graph.add_edge("answer_generation", END)
        return graph.compile()
    except ImportError: return None

def run_workflow(question: str, document_text: str) -> dict:
    workflow = build_workflow(); initial = {"question": question, "document_text": document_text}
    if workflow is None:
        state = {**initial, **process_question(initial)}; state.update(retrieve_documents(state)); state.update(validate_context(state)); state.update(generate_answer(state))
    else: state = workflow.invoke(initial)
    return {"answer": state["answer"], "sources": state.get("sources", [])}
