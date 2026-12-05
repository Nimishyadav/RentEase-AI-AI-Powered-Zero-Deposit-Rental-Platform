# 🏠 RentEase AI – AI-Powered Zero-Deposit Rental Platform

**A smarter way to rent homes without the burden of a large upfront security deposit.**

RentEase AI is an AI-powered rental platform designed to simplify the rental experience for tenants and landlords. It introduces a monthly contribution-based alternative to traditional security deposits, along with intelligent rental assistance, rental agreement analysis, and automated rental workflows.

The platform combines **Generative AI, Retrieval-Augmented Generation (RAG), and workflow automation** to make renting more accessible, transparent, and convenient.

---

## 🚀 Problem Statement

Traditional rental systems often require tenants to pay a large security deposit upfront. This creates financial pressure, especially for students, working professionals, and people relocating to new cities.

Landlords also face challenges related to tenant verification, rental agreements, property management, and security deposit handling.

**RentEase AI aims to address these challenges** through a technology-driven rental platform with a flexible monthly contribution model and AI-powered assistance.

---

## ✨ Key Features

### 🏡 1. Property Listings
- Browse available rental properties.
- View property details, rent, and other information.
- Generate AI-powered property descriptions.

### 💰 2. Zero-Deposit Contribution Model
- Alternative to paying a large upfront security deposit.
- Monthly contribution tracking alongside rent.
- Configurable contribution and refund calculations.
- Move-in and move-out contribution tracking.
- Illustrative refund estimation.

### 🤖 3. AI Rental Assistant
- Answer rental-related questions.
- Help tenants understand rental processes.
- Provide assistance with common landlord and tenant queries.
- Use LLM-powered responses.

### 📄 4. Rental Agreement Analyzer
- Upload rental agreement documents.
- Extract and process document content.
- Ask questions about agreement clauses.
- Retrieve relevant information using RAG.
- Generate context-based answers from available document content.

### 🧠 5. AI-Powered Property Description Generator
- Generate professional property descriptions.
- Convert basic property details into readable listings.
- Reduce manual listing-writing effort.

### 📊 6. Tenant & Landlord Dashboard
- Separate tenant and landlord views.
- Track rental information.
- Monitor monthly contributions.
- View rental and move-out information.

### 🔄 7. Move-Out & Refund Simulation
- Simulate the tenant move-out process.
- Calculate illustrative contribution and refund amounts.
- Display a transparent breakdown of the calculation.

---

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | SQLite, SQLAlchemy |
| API Validation | Pydantic |
| Generative AI | LLM API (configurable) |
| AI Orchestration | LangChain, LangGraph |
| RAG | FAISS, Sentence Transformers |
| Document Processing | PyMuPDF |
| Data Processing | Pandas, NumPy |
| Testing | Pytest |
| Containerization | Docker (optional) |

---

## 🏗️ System Architecture

```text
                 RentEase AI Platform
                         |
          +--------------+--------------+
          |                             |
     Streamlit UI                  FastAPI Backend
          |                             |
          |                       API Endpoints
          |                             |
          +--------------+--------------+
                         |
                  Application Logic
                         |
       +-----------------+-----------------+
       |                 |                 |
  Rental Module      AI Modules       Database
       |                 |                 |
  Properties       LangChain          SQLite
  Contributions   LangGraph         SQLAlchemy
  Move-out         RAG
                   FAISS
                   LLM API
```

---

## 🧠 Generative AI & RAG Workflow

RentEase AI uses Generative AI to provide intelligent rental assistance and document understanding.

### Rental Agreement Analysis

```text
Upload Agreement
       |
       v
Document Processing
       |
       v
Text Extraction
       |
       v
Text Chunking
       |
       v
Sentence Transformers
       |
       v
FAISS Vector Database
       |
       v
Relevant Context Retrieval
       |
       v
LLM Processing
       |
       v
Context-Based Answer
```

### AI Rental Assistant
- Processes user queries.
- Uses an LLM to generate responses.
- Supports rental-related assistance.
- Can be extended with LangGraph-based workflows.

---

## 📂 Project Structure

```text
RentEase-AI/
│
├── app.py
├── backend/
├── frontend/
├── src/
├── database/
├── uploads/
├── tests/
│
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── Dockerfile
```

*Note: Adjust this structure to match the actual folders and files in your repository.*

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/rent-ease-ai.git
cd rent-ease-ai
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**Windows**
```bash
.venv\Scripts\activate
```

**Linux / macOS**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using `.env.example` and add the required API credentials.

```env
LLM_API_KEY=your_api_key
```

Never commit your actual `.env` file or API keys to GitHub.

### 5. Run the Application

Use the actual entry points configured in your project.

For example:

```bash
streamlit run app.py
```

If your backend runs separately:

```bash
uvicorn main:app --reload
```

---

## 🔐 Security & Important Notes

- Do not upload API keys, passwords, or private user documents.
- Keep environment variables outside version control.
- Use sample data for demonstrations.
- Validate uploaded documents and user inputs.

**Important:** RentEase AI is currently an educational/prototype platform. Its monthly contribution and refund calculations are illustrative simulations, not actual insurance, financial guarantees, or legally binding deposit arrangements. No real payments or guaranteed refunds are implied.

---

## 🔮 Future Enhancements

- Real payment gateway integration.
- Secure tenant and landlord authentication.
- Digital rental agreement generation.
- Tenant verification workflows.
- AI-powered property recommendations.
- Advanced fraud detection.
- Cloud deployment and scalable database.
- Legally compliant deposit-alternative partnerships.

---

## 🎯 Project Objective

The objective of RentEase AI is to explore how Artificial Intelligence, Generative AI, and modern backend technologies can improve traditional rental processes.

It aims to create a more transparent and accessible rental experience while reducing the initial financial burden on tenants.

<img width="1917" height="911" alt="Screenshot 2026-12-05 195844" src="https://github.com/user-attachments/assets/9c777342-0876-4f9c-bb55-3cceef836568" />
<img width="1527" height="837" alt="Screenshot 2026-12-05 200147" src="https://github.com/user-attachments/assets/87564582-13d9-4625-93d4-c35d531db535" />
<img width="1533" height="835" alt="Screenshot 2026-12-05 200048" src="https://github.com/user-attachments/assets/3688cd86-e81a-4e7f-9072-faee56ea3fde" />
<img width="1530" height="831" alt="Screenshot 2026-12-05 195942" src="https://github.com/user-attachments/assets/c0b7cc8c-1f18-4b84-9222-15c688e1884f" />




---

