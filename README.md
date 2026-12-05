# RentEase AI

An educational zero-deposit rental platform MVP built with Python, Streamlit, FastAPI and SQLite. It demonstrates a modular full-stack application, deterministic financial calculations, simulated rental workflows, and optional grounded GenAI document analysis.

> **Simulation notice:** This project does not collect money, issue insurance, promise refunds, or claim regulatory approval. All contributions, payment history, move-out inspections and refund values are illustrative simulations only.

## Problem statement

Rental deposits can create a large upfront cash burden. RentEase AI explores a contribution-based alternative as a software prototype, while making the assumptions visible and keeping calculations deterministic. It is not a financial product or real rental service.

## Features

- Professional Streamlit application with home, searchable property listings, details dialog, calculator, tenant dashboard, landlord dashboard, and AI assistant.
- FastAPI REST API with property search/create, calculator, dashboards, simulated move-out/damage reports, PDF upload and Q&A, policy chat, and listing description endpoint.
- SQLAlchemy models for users, properties, agreements, contributions, payment records, uploads, move-outs, damage reports and chat history.
- SQLite auto-initialization and fictional sample data.
- Configurable Python calculator; no LLM performs arithmetic.
- PDF text extraction with PyMuPDF; uploads limited to 10 MB.
- Optional Groq/LangChain answer generation, Sentence Transformers embeddings, FAISS retrieval and LangGraph workflow. Without a key, the app still works and returns local retrieved excerpts rather than pretending to generate an AI answer.
- Local policy knowledge source with explicit simulation boundaries.

## Architecture

```mermaid
flowchart LR
  User[User] --> UI[Streamlit UI]
  UI --> Logic[Python services]
  UI --> API[FastAPI REST API]
  API --> DB[(SQLite / SQLAlchemy)]
  Logic --> Calc[Deterministic calculator]
  Logic --> PDF[PyMuPDF extraction]
  PDF --> RAG[Chunk and retrieve]
  RAG --> Emb[Sentence Transformers]
  Emb --> FAISS[FAISS index]
  FAISS --> Graph[LangGraph workflow]
  Graph --> Groq[Optional Groq via LangChain]
  Graph --> UI
```

## Technology

Python 3.11+, Streamlit, FastAPI, SQLAlchemy, Pydantic, SQLite, Pandas, NumPy, Altair, PyMuPDF, pytest; optional LangChain, LangGraph, Groq, Sentence Transformers and FAISS.

## Windows setup (PowerShell)

```powershell
cd "C:\path\to\RentEase-AI"
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

The core app is usable without optional AI packages or a Groq key. For live AI/RAG, install the optional packages from `requirements.txt`, then put a Groq key in `.env`:

```dotenv
GROQ_API_KEY=your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

Never commit `.env`. The default SQLite file is `rentease.db` in the project directory. Override with `DATABASE_URL` when needed.

## Run the application

In two PowerShell windows, from the project root:

```powershell
# Terminal 1 — backend at http://127.0.0.1:8000
uvicorn backend.main:app --reload
```

```powershell
# Terminal 2 — frontend at http://localhost:8501
streamlit run app.py
```

The Streamlit experience can also run standalone; it initializes the local database itself. FastAPI's interactive documentation is at `http://127.0.0.1:8000/docs`.

## AI and RAG flow

1. PyMuPDF extracts text per page; page labels are retained.
2. Text is split into overlapping chunks.
3. When Sentence Transformers and FAISS are installed, embeddings are ranked using an in-memory FAISS inner-product index. A local keyword retrieval fallback keeps document lookup usable when they are absent.
4. LangGraph processes the question, retrieves chunks, validates that context exists, and generates an answer.
5. LangChain calls the configured Groq model only when `GROQ_API_KEY` is present. Prompts require answers grounded in supplied text and page references.

No-key mode returns relevant excerpts and clearly says live AI explanation is unavailable. Uploaded agreements are stored as extracted text in the local database; do not upload sensitive documents to an untrusted deployment.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health and simulation mode |
| GET / POST | `/api/properties` | Search listings / create listing |
| GET | `/api/properties/{id}` | Listing details |
| POST | `/api/calculator` | Deterministic estimate |
| GET | `/api/tenant/dashboard` | Tenant demo summary and payments |
| GET | `/api/landlord/dashboard` | Listings, occupancy, move-out queue |
| POST | `/api/move-outs` | Create simulated move-out request |
| POST | `/api/damage-reports` | Record simulated inspection report |
| POST | `/api/documents/upload` | Extract and save a PDF (10 MB max) |
| POST | `/api/documents/{id}/ask?question=...` | Ask against uploaded agreement |
| POST | `/api/chat?question=...` | Ask grounded sample-policy question |
| POST | `/api/ai/property-description?...` | Optional Groq description draft |

See `/docs` for request schemas and validation details.

## Tests

```powershell
pytest -q
```

## Screenshots

![RentEase AI home dashboard](https://github.com/user-attachments/assets/9c777342-0876-4f9c-bb55-3cceef836568)

![RentEase AI listings](https://github.com/user-attachments/assets/87564582-13d9-4625-93d4-c35d531db535)

![RentEase AI rental calculator](https://github.com/user-attachments/assets/3688cd86-e81a-4e7f-9072-faee56ea3fde)

![RentEase AI dashboard](https://github.com/user-attachments/assets/c0b7cc8c-1f18-4b84-9222-15c688e1884f)

## Future improvements

- Authentication and tenant/landlord authorization.
- PostgreSQL migration and Alembic migrations.
- Persisted FAISS indexes and OCR support for scanned documents.
- Admin claim review and explicit configurable damage/refund policy.
- Real integration tests, observability and deployment hardening.
- Accessible, responsive production frontend and real listing media/licensing.

## Resume-ready description

Built a Python rental-platform MVP with Streamlit, FastAPI and SQLAlchemy/SQLite, including validated REST endpoints, property search and management, dashboards, simulated move-out workflows, and deterministic contribution/refund estimates. Added optional Groq/LangChain and LangGraph agreement Q&A with PyMuPDF extraction, page-aware retrieval, Sentence Transformers embeddings and FAISS, plus no-key fallbacks and pytest coverage.
