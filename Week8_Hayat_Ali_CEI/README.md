# Claudex
## 🧠 AI Agent System
### Major Project | Single Agent Systems & Agent Pipelines

A full-stack AI Agent application demonstrating all concepts from the course:
**Stateful Directed Graphs**, **Conditional Routing**, **RAG Pipeline**, 
**Multi-Tool Orchestration**, **Trajectory Evaluation**, and more.

---

## 🏗️ Architecture

```
USER → Flask API → LangGraph Agent → [Planner → Router → Tool/RAG → LLM → Validator]
                                                                              ↓
                                                              Retry Loop (max 3×)
```

### Agent Pipeline (LangGraph StateGraph)
```
Input → Planner → Conditional Router → Calculator   ┐
                                     → Weather       ├→ LLM → Validator → [END or Retry]
                                     → Web Search    │
                                     → Keyword       ┤
                                     → RAG Retrieval ┘
```

---

## 🚀 Quick Start

### Step 1 — Get a Free API Key
Go to [https://console.groq.com](https://console.groq.com) and create a free account.
Copy your API key.

### Step 2 — Configure Environment
Open `.env` and paste your key:
```
GROQ_API_KEY=your_key_here
```

### Step 3 — Activate Virtual Environment
```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# Windows CMD
.venv\Scripts\activate.bat
```

### Step 4 — Run the Server
```bash
python app.py
```

### Step 5 — Open the App
Navigate to: **http://localhost:5000**

---

## 📁 Project Structure

```
AI-Agent/
├── .venv/                    ← Virtual environment
├── app.py                    ← Flask entry point
├── config.py                 ← All configuration
├── requirements.txt          ← Dependencies
├── .env                      ← YOUR API KEYS (don't commit!)
│
├── agents/
│   ├── agent.py              ← LangGraph pipeline (main orchestrator)
│   ├── router.py             ← Conditional routing logic
│   ├── planner.py            ← Task planning
│   └── evaluator.py          ← Trajectory evaluation & metrics
│
├── rag/
│   ├── loader.py             ← PDF/TXT document loading
│   ├── splitter.py           ← Text chunking
│   ├── embeddings.py         ← HuggingFace embeddings
│   ├── retriever.py          ← Retrieval pipeline
│   └── vectorstore.py        ← FAISS vector store
│
├── llm/
│   ├── model.py              ← LLM factory (Groq/OpenAI/Gemini)
│   └── prompt.py             ← All prompt templates
│
├── memory/
│   └── conversation.py       ← Multi-turn conversation buffer
│
├── tools/
│   ├── calculator.py         ← Safe math evaluator
│   ├── weather.py            ← OpenWeatherMap API
│   ├── search.py             ← DuckDuckGo/Tavily search
│   └── keyword.py            ← YAKE keyword extraction
│
├── routes/
│   └── chat.py               ← Flask API endpoints
│
└── static/
    ├── index.html            ← Single-page app
    ├── css/style.css         ← Dark glassmorphism UI
    └── js/
        ├── app.js            ← Main app bootstrap
        ├── chat.js           ← Chat interface
        └── upload.js         ← File upload
```

---

## 🔌 API Endpoints

| Method | Endpoint             | Description                        |
|--------|----------------------|------------------------------------|
| POST   | `/api/chat`          | Send message to the agent          |
| POST   | `/api/upload`        | Upload PDF/TXT for RAG             |
| GET    | `/api/history`       | Get conversation history           |
| POST   | `/api/clear`         | Clear session memory               |
| POST   | `/api/reset-knowledge` | Remove all uploaded documents    |
| GET    | `/api/health`        | Server health + config status      |
| GET    | `/api/metrics`       | Aggregate performance metrics      |

### Example – Chat Request
```json
POST /api/chat
{
  "query": "What is sqrt(144) + 2^10?",
  "session_id": "optional-session-id"
}
```

### Example – Chat Response
```json
{
  "session_id": "sess-...",
  "response": "✓ sqrt(144) + 2**10 = **1036**",
  "route": "calculator",
  "tool_name": "Calculator",
  "plan": "1. Parse expression...",
  "trajectory": [
    {"node": "input_validation", "status": "success", "duration_ms": 1.0},
    {"node": "planner", "status": "success", "duration_ms": 12.3},
    {"node": "calculator_tool", "status": "success", "duration_ms": 0.8},
    {"node": "llm_generation", "status": "success", "duration_ms": 945.2},
    {"node": "validator", "status": "success", "duration_ms": 0.5}
  ],
  "metrics": {
    "total_time_ms": 980.5,
    "node_count": 5,
    "route": "calculator",
    "quality_score": 100,
    "success": true,
    "task_completion": 1.0
  }
}
```

---

## 🧰 Tools Available

| Tool | Trigger Keywords | Description |
|------|-----------------|-------------|
| 🧮 Calculator | calculate, compute, math, + - * / | Safe AST-based evaluator |
| 🌤️ Weather | weather, temperature, rain, wind | OpenWeatherMap API |
| 🔍 Web Search | search, latest, news, who is | DuckDuckGo / Tavily |
| 🔑 Keywords | keywords, extract, topics | YAKE extraction |
| 📄 Documents | document, PDF, uploaded | FAISS RAG retrieval |

---

## 🔑 Optional API Keys

| Service | Free Tier | Purpose |
|---------|-----------|---------|
| [Groq](https://console.groq.com) | ✅ Yes | LLM (Llama 3.3) — **Required** |
| [OpenWeatherMap](https://openweathermap.org/api) | ✅ Yes | Weather tool |
| [Tavily](https://tavily.com) | ✅ Yes | Better search results |
| [OpenAI](https://platform.openai.com) | ❌ Paid | GPT-4o (optional) |
| [MongoDB Atlas](https://mongodb.com/atlas) | ✅ Free tier | Session persistence |

---

## 📚 Course Concepts Demonstrated

| Concept | Where |
|---------|-------|
| Stateful Directed Graph | `agents/agent.py` — LangGraph StateGraph |
| Nodes & Edges | Each `node_*` function + `add_edge()` calls |
| Conditional Routing | `route_to_tool()` function + router module |
| Cycles/Retry Loops | `should_retry_or_end()` + retry node |
| Single-Agent Simulation | One agent with multiple internal roles |
| JSON Schema Tools | LangChain `@tool` decorator |
| Sequential/Parallel Calls | Sequential in graph; parallel in tool layer |
| Error Handling | Try/except in every node + retry mechanism |
| Trajectory Evaluation | `agents/evaluator.py` + UI trajectory panel |
| Task Completion & Cost | Metrics in `agents/evaluator.py` + `/api/metrics` |
