"""Configurable Groq LLM adapter. No key means no pretend generated content."""
import os

def is_ai_available() -> bool: return bool(os.getenv("GROQ_API_KEY"))

def _llm():
    if not is_ai_available(): raise RuntimeError("Live AI requires GROQ_API_KEY. PDF text extraction and the rest of the app still work without it.")
    try: from langchain_groq import ChatGroq
    except ImportError as exc: raise RuntimeError("Install the optional AI dependencies from requirements.txt to enable Groq features.") from exc
    return ChatGroq(model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"), temperature=0.1, api_key=os.getenv("GROQ_API_KEY"))

def answer_grounded(question: str, context: str) -> str:
    from langchain_core.messages import HumanMessage, SystemMessage
    result = _llm().invoke([SystemMessage(content="Answer only from the supplied source. Cite page labels when present. If the source does not say, clearly state information was not found. Do not infer legal or financial rules."), HumanMessage(content=f"SOURCE:\n{context}\n\nQUESTION:\n{question}")])
    return str(result.content)

def generate_property_description(location: str, bedrooms: int, rent: float, amenities: str, property_type: str) -> str:
    from langchain_core.messages import HumanMessage, SystemMessage
    result = _llm().invoke([SystemMessage(content="Write an honest, polished 70-100 word rental listing using only provided facts. Do not invent features."), HumanMessage(content=f"Type: {property_type}; location: {location}; bedrooms: {bedrooms}; rent: ₹{rent:,.0f}/month; amenities: {amenities}")])
    return str(result.content)
