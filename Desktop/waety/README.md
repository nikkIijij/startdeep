# Flood Risk Information Assistant

AI-powered flood risk information and early preparedness assistant aligned with **SDG 13 (Climate Action)**, **SDG 11 (Sustainable Cities)**, and **SDG 3 (Good Health)**.

## Features

- **Conversational AI Chatbot** — Ask flood safety questions in natural language
- **RAG Knowledge Base** — Retrieves verified information from disaster preparedness documents
- **IBM Granite Integration** — Generates clear, personalized responses via watsonx.ai
- **Agentic AI Workflow** — Four specialized agents: Risk Retriever, Safety Analyzer, Response Generator, Checklist Generator
- **AI Flood Risk Score** — Assess flood risk based on location factors
- **Preparedness Checklist** — Track emergency readiness with local progress saving
- **Multilingual Support** — English, Hindi, and Gujarati

## Architecture

```
User → Chat Interface → AI Assistant (Agent Workflow)
                              ↓
                        RAG Knowledge Base
                              ↓
                     Flood Safety Documents
                              ↓
                    IBM Granite (Response Generation)
```

## Quick Start

### 1. Install dependencies

```bash
cd waety
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure environment (optional)

Copy `.env.example` to `.env` and add IBM watsonx credentials for live Granite responses:

```bash
copy .env.example .env
```

The app works in **demo mode** without API keys — it uses RAG-retrieved content directly.

### 3. Run the server

```bash
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000** in your browser.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check and system status |
| POST | `/api/chat` | Send a flood safety question |
| POST | `/api/risk-score` | Calculate AI flood risk score |
| GET | `/api/checklist` | Get default preparedness checklist |

### Chat Example

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What should I pack in an emergency bag?", "language": "English"}'
```

### Risk Score Example

```bash
curl -X POST http://localhost:8000/api/risk-score \
  -H "Content-Type: application/json" \
  -d '{"area_name": "Varanasi Riverside", "distance_from_river": "very_close", "rainfall_level": "heavy", "drainage_condition": "poor", "elevation": "low_lying"}'
```

## Knowledge Base

Documents in `data/knowledge/` cover:

- Before flood preparation
- During flood safety actions
- After flood recovery and health
- Emergency kit checklist
- Water safety guidelines
- Evacuation planning

## Responsible AI

- Responses are sourced from verified disaster preparedness guidelines
- Clear disclaimer that the assistant does not replace emergency services
- No unnecessary personal data storage
- Accessible to users regardless of technical knowledge

## Tech Stack

- **Backend:** Python, FastAPI
- **RAG:** ChromaDB + Sentence Transformers
- **LLM:** IBM Granite via watsonx.ai
- **Frontend:** HTML, CSS, JavaScript

## Project Structure

```
waety/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Settings
│   ├── agents/
│   │   ├── llm.py           # IBM Granite client
│   │   └── workflow.py      # Agentic workflow
│   ├── rag/
│   │   └── retriever.py     # Document retrieval
│   └── services/
│       └── risk_score.py    # Flood risk scoring
├── data/knowledge/          # Flood safety documents
├── frontend/                # Web UI
├── requirements.txt
└── README.md
```

## License

Educational / internship project.
