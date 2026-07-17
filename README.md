# MedCRM – AI-First HCP Interaction Logger

An AI-first CRM module where pharmaceutical sales reps log Healthcare Professional (HCP) interactions entirely through a conversational AI interface. The left form panel is **read-only** — every field is populated by AI tools invoked via a LangGraph agent.

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                         React + Redux (Vite)                     │
│  ┌───────────────────────┐        ┌───────────────────────────┐  │
│  │  Left: Structured Form │        │  Right: AI Chat Assistant  │  │
│  │  (controlled by Redux) │◄──────►│  (sends prompt to backend)│  │
│  └───────────────────────┘  Redux  └───────────────────────────┘  │
│              store dispatches update both panels                  │
└───────────────────────────────┬────────────────────────────────────┘
                                 │ REST (axios)
┌────────────────────────────────▼────────────────────────────────────┐
│                        FastAPI Backend                              │
│  /api/chat            → runs LangGraph agent turn                   │
│  /api/interaction/*    → CRUD / persistence                          │
│  /api/hcp/search       → HCP autocomplete                            │
├────────────────────────────────────────────────────────────────────┤
│                       LangGraph Agent Graph                         │
│  StateGraph: AgentState (interaction draft + chat history)          │
│  LLM: Groq gemma2-9b-it                                            │
│  5 Tool Nodes (see below)                                           │
└───────────────────────────────┬───────────────────────────────────┘
                                 │ SQLAlchemy
┌────────────────────────────────▼────────────────────────────────────┐
│                         PostgreSQL 15                                │
│  hcps, interactions, materials_shared, samples_distributed,          │
│  followups, chat_messages                                            │
└────────────────────────────────────────────────────────────────────┘
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + Vite, Redux Toolkit, Axios, Lucide Icons |
| Backend | FastAPI, LangGraph, LangChain |
| LLM | Groq `gemma2-9b-it` (fallback: `llama-3.3-70b-versatile`) |
| Database | PostgreSQL 15 (via Docker) |
| Styling | Vanilla CSS (Inter font, dark theme, glassmorphism) |

## LangGraph Tools

| # | Tool | Purpose |
|---|------|---------|
| 1 | `log_interaction` | Parse free-text and populate empty form fields from a natural language interaction description |
| 2 | `edit_interaction` | Modify only the specific fields the user explicitly mentions (selective patch) |
| 3 | `add_material_or_sample` | Append materials/samples to their respective lists (avoids duplicates) |
| 4 | `suggest_followups` | Generate 2–4 AI-suggested follow-up actions based on interaction context |
| 5 | `schedule_followup` | Commit an accepted follow-up suggestion to the database with due date |

## Setup Instructions

### Prerequisites
- Docker & Docker Compose
- Node.js 18+
- Python 3.11+
- Groq API Key ([get one here](https://console.groq.com/keys))

### 1. Clone & Configure
```bash
git clone <repo-url>
cd hcp-crm

# Set up environment variables
cp backend/.env.example backend/.env
# Edit backend/.env and add your GROQ_API_KEY
```

### 2. Start PostgreSQL
```bash
docker-compose up -d postgres
```

### 3. Start Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 4. Start Frontend
```bash
cd frontend
npm install
npm run dev
```

### 5. Open the App
Navigate to [http://localhost:5173](http://localhost:5173)

## Usage

1. The app opens with a blank interaction draft
2. Type a natural language description in the chat panel, e.g.:
   > "I met with Dr. Sarah Chen today to discuss OncoBoost Phase III results. She was very positive about the efficacy data. I shared the clinical trial summary."
3. The AI extracts all entities and fills the form automatically
4. Correct any field by typing:
   > "Actually, the meeting was yesterday, not today"
5. Add materials/samples:
   > "I also gave her 2 samples of CardioFlow 10mg"
6. Get follow-up suggestions:
   > "Can you suggest follow-up actions?"
7. Click a suggestion chip to schedule it
8. Click "Log Interaction" to finalize

## Project Structure

```
task/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── InteractionForm.jsx  (read-only form)
│   │   │   ├── ChatPanel.jsx        (AI chat interface)
│   │   │   └── FollowupChips.jsx    (suggestion chips)
│   │   ├── redux/
│   │   │   ├── store.js
│   │   │   └── interactionSlice.js
│   │   ├── api/client.js
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── main.py                  (FastAPI entry)
│   │   ├── agent/
│   │   │   ├── graph.py             (LangGraph StateGraph)
│   │   │   ├── tools.py             (5 LangChain tools)
│   │   │   ├── state.py             (AgentState TypedDicts)
│   │   │   └── llm.py               (Groq LLM config)
│   │   ├── models/models.py         (SQLAlchemy ORM)
│   │   ├── db/session.py            (DB engine & session)
│   │   └── routers/
│   │       ├── chat.py              (POST /api/chat)
│   │       ├── interaction.py       (CRUD)
│   │       └── hcp.py               (search)
│   ├── requirements.txt
│   └── .env.example
├── docker-compose.yml
└── README.md
```

## Key Design Decision

**Core UX Rule:** The left form is NEVER edited by direct user typing. Every field mutation flows:

```
chat input → /api/chat → LangGraph tool → JSON patch → Redux applyFormPatch → form re-render
```

## Known Limitations

- Voice note transcription (Tool #5 alternative) not yet implemented
- No authentication/authorization
- Single interaction at a time (no list/history view)
- LLM responses may occasionally require rephrasing for accurate field extraction

## License

MIT
