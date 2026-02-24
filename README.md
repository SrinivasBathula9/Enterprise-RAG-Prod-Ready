# 🚀 Enterprise RAG — Agentic AI Knowledge Platform

<div align="center">

![Enterprise RAG Banner](https://img.shields.io/badge/Enterprise%20RAG-Agentic%20AI-blueviolet?style=for-the-badge&logo=openai)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic-orange?style=for-the-badge)
![React](https://img.shields.io/badge/React-18+-61DAFB?style=for-the-badge&logo=react)
![Qdrant](https://img.shields.io/badge/Qdrant-VectorDB-DC143C?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**A production-grade, multi-tenant Retrieval-Augmented Generation (RAG) platform powered by LangGraph agents, Gemini 2.0 Flash, and Qdrant vector search — built for enterprise knowledge management at scale.**

[Features](#-features) · [Architecture](#-high-level-architecture) · [Quick Start](#-quick-start) · [API Reference](#-api-reference) · [Operations Runbook](#-operations-runbook)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [High-Level Architecture](#-high-level-architecture)
- [Tech Stack](#-tech-stack)
- [Use Cases](#-use-cases)
- [Sequence Diagrams](#-sequence-diagrams)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [Configuration](#-configuration)
- [API Reference](#-api-reference)
- [Operations Runbook](#-operations-runbook)
- [Security](#-security)
- [Contributing](#-contributing)

---

## 🌟 Overview

**Enterprise RAG** is a full-stack, agentic AI platform that bridges your private organizational knowledge with the power of large language models. Unlike simple chatbot integrations, this system employs a **LangGraph state machine agent** that intelligently decides whether to:

- 🔍 **Retrieve** documents from your private vector database
- 🌐 **Search the web** for real-time information
- 🧠 **Reason directly** from the LLM's parametric knowledge

Every interaction is **multi-tenant isolated**, fully **audit-logged**, and streamed token-by-token to the frontend via **Server-Sent Events (SSE)**.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **Agentic RAG** | LangGraph state machine with tool-use: document retrieval + live web search |
| 🏢 **Multi-Tenancy** | Qdrant payload-level tenant isolation — each tenant's documents are fully segregated |
| ⚡ **Streaming Responses** | Token-by-token SSE streaming with real-time tool-call status indicators |
| 📄 **Document Ingestion** | Upload PDFs, TXT, and multi-format documents → auto-chunked → vectorized → stored |
| 🧵 **Session Persistence** | Thread-aware conversation history stored in PostgreSQL via AuditLog |
| 📊 **Audit Logging** | Every query, response, latency, and source is logged for compliance & analytics |
| 🌍 **Live Web Search** | DuckDuckGo Lite async search with automatic graceful fallback |
| 🎨 **Modern UI** | React + TypeScript + Vite frontend with glassmorphic chat interface |
| 🐳 **Dockerized** | One-command infrastructure spin-up (PostgreSQL, Qdrant, Redis) |
| 🔌 **Multi-LLM** | Pluggable support: Google Gemini, OpenAI GPT, Anthropic Claude |

---

## 🏛 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          ENTERPRISE RAG PLATFORM                        │
│                                                                         │
│  ┌──────────────────────┐          ┌──────────────────────────────────┐ │
│  │   React / TypeScript │          │       FastAPI Backend             │ │
│  │   Vite Frontend      │◄────────►│       (Port 8000)                │ │
│  │   (Port 5173)        │  REST /  │                                  │ │
│  │                      │   SSE    │  ┌────────────────────────────┐  │ │
│  │  ┌────────────────┐  │          │  │     LangGraph Agent        │  │ │
│  │  │  Chat UI       │  │          │  │   ┌──────────────────────┐ │  │ │
│  │  │  (Streaming)   │  │          │  │   │  AgentState Machine  │ │  │ │
│  │  └────────────────┘  │          │  │   │  ┌────────┐          │ │  │ │
│  │  ┌────────────────┐  │          │  │   │  │ Agent  │          │ │  │ │
│  │  │  Knowledge     │  │          │  │   │  │ (LLM)  │          │ │  │ │
│  │  │  Base (Upload) │  │          │  │   │  └───┬────┘          │ │  │ │
│  │  └────────────────┘  │          │  │   │      │  tool_calls?  │ │  │ │
│  └──────────────────────┘          │  │   │  ┌───▼────┐          │ │  │ │
│                                    │  │   │  │ Tools  │          │ │  │ │
│                                    │  │   │  │ Node   │          │ │  │ │
│                                    │  │   │  └───┬────┘          │ │  │ │
│                                    │  │   │      │               │ │  │ │
│                                    │  │   │  ┌───▼──────────┐    │ │  │ │
│                                    │  │   │  │  Tool Suite  │    │ │  │ │
│                                    │  │   │  │ ┌──────────┐ │    │ │  │ │
│                                    │  │   │  │ │ retrieve │ │    │ │  │ │
│                                    │  │   │  │ │documents │ │    │ │  │ │
│                                    │  │   │  │ └──────────┘ │    │ │  │ │
│                                    │  │   │  │ ┌──────────┐ │    │ │  │ │
│                                    │  │   │  │ │web_search│ │    │ │  │ │
│                                    │  │   │  │ └──────────┘ │    │ │  │ │
│                                    │  │   │  └──────────────┘    │ │  │ │
│                                    │  │   └──────────────────────┘ │  │ │
│                                    │  └────────────────────────────┘  │ │
│                                    └──────────────────────────────────┘ │
│                                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                  │
│  │  PostgreSQL  │  │   Qdrant     │  │    Redis     │                  │
│  │  (Port 5433) │  │  (Port 6333) │  │  (Port 6379) │                  │
│  │              │  │              │  │              │                  │
│  │  • Tenants   │  │  • Vectors   │  │  • Cache     │                  │
│  │  • Users     │  │  • Tenant    │  │  • Task      │                  │
│  │  • Documents │  │    Isolation │  │    Queue     │                  │
│  │  • AuditLogs │  │  • HNSW idx  │  │    (Celery)  │                  │
│  └──────────────┘  └──────────────┘  └──────────────┘                  │
└─────────────────────────────────────────────────────────────────────────┘
```

### Agent State Machine (LangGraph)

```
            ┌─────────────┐
     START  │             │
    ────────►   AGENT     │◄──────────────────────┐
            │  (Gemini    │                        │
            │  2.0 Flash) │                        │
            └──────┬──────┘                        │
                   │                               │
         ┌─────────▼──────────┐                    │
         │  should_continue() │                    │
         └─────────┬──────────┘                    │
                   │                               │
         ┌─────────▼──────────┐    ┌───────────────┴──────────┐
         │ has tool_calls?    │    │       TOOL NODE            │
         │                    ├───►│  • retrieve_documents()   │
         │  YES ──────────────┘    │  • web_search()           │
         │  NO  ──► END            └───────────────────────────┘
         └────────────────────┘
```

---

## 🛠 Tech Stack

### Backend

| Layer | Technology | Purpose |
|---|---|---|
| **API Framework** | FastAPI + Uvicorn | Async REST API, SSE streaming |
| **Agent Engine** | LangGraph | Stateful agentic workflow DAG |
| **LLM** | Google Gemini 2.0 Flash | Primary reasoning model |
| **LLM (Alt)** | OpenAI GPT-4, Anthropic Claude | Pluggable alternatives |
| **Embeddings** | HuggingFace `all-MiniLM-L6-v2` | 384-dimensional semantic vectors |
| **Vector DB** | Qdrant 1.12.x | ANN search with tenant isolation |
| **Relational DB** | PostgreSQL 15 | Tenants, users, documents, audit logs |
| **Cache / Queue** | Redis 7 + Celery | Task queuing, caching |
| **ORM** | SQLAlchemy + Alembic | DB schema management |
| **Web Search** | DuckDuckGo Lite (HTTPX) | Real-time web retrieval |
| **Doc Parsing** | `unstructured`, `pypdf` | Multi-format document ingestion |
| **Validation** | Pydantic v2 | Request/response schemas |

### Frontend

| Layer | Technology | Purpose |
|---|---|---|
| **Framework** | React 18 + TypeScript | Component-based UI |
| **Build Tool** | Vite | Lightning-fast HMR dev server |
| **Styling** | Vanilla CSS (glassmorphic) | Custom design system |
| **HTTP/SSE** | Fetch API + EventSource | Streaming token consumption |
| **Linting** | ESLint | Code quality |

### Infrastructure

| Component | Technology | Ports |
|---|---|---|
| **Container Orchestration** | Docker Compose | — |
| **PostgreSQL** | postgres:15-alpine | 5433 → 5432 |
| **Vector Database** | qdrant/qdrant:latest | 6333, 6334 |
| **Cache** | redis:7-alpine | 6379 |

---

## 💼 Use Cases

### 1. 🏢 Enterprise Knowledge Management
Upload internal policy documents, SOPs, product manuals, and HR handbooks. Employees can query them in natural language without exposing confidential data across tenants.

### 2. 📚 Legal & Compliance Q&A
Ingest contracts, regulatory documents, and compliance guidelines. The agent retrieves precise clauses with source attribution and logs every interaction for audit trails.

### 3. 🔬 Research & Development Assistant
Scientists and engineers can upload research papers, lab reports, and technical specs. The agent intelligently switches between internal document retrieval and live web search for the latest developments.

### 4. 🎓 E-Learning & Onboarding
Organizations can build a private knowledge assistant for new employees, answering onboarding questions from employee handbooks while supplementing with live information when needed.

### 5. 📊 Customer Support Automation
Upload product documentation and FAQs to power a customer-facing support agent. Session persistence maintains context across multi-turn conversations.

### 6. 🔐 Multi-Tenant SaaS AI Feature
Embed as a white-label RAG service inside a SaaS product — each customer's data is completely isolated at the vector payload level.

---

## 🔄 Sequence Diagrams

### Chat with Streaming (Primary Flow)

```
User         Frontend          FastAPI       LangGraph         Qdrant          Gemini
 │               │                │             │                │               │
 │──[Send msg]──►│                │             │                │               │
 │               │──[POST /chat]─►│             │                │               │
 │               │   stream=true  │             │                │               │
 │               │                │──[ainvoke]─►│                │               │
 │               │                │             │──[call_model]─►│               │
 │               │                │             │                │──[invoke]────►│
 │               │                │             │                │               │
 │               │                │             │◄──[tool_calls]─│◄──────────────│
 │               │                │             │                │               │
 │               │                │             │──[retrieve_docs]──►│           │
 │               │                │             │◄──[doc chunks]─────│           │
 │               │                │             │                │               │
 │               │◄──[SSE token]──│◄──[stream]──│──[final LLM]──►│──────────────►│
 │◄──[rendered]──│    (token by   │             │◄──[response]───│◄──────────────│
 │               │     token)     │             │                │               │
 │               │                │──[AuditLog]►│ (PostgreSQL)   │               │
 │               │                │             │                │               │
```

### Document Ingestion Flow

```
User         Frontend          FastAPI       Ingestion         Qdrant       PostgreSQL
 │               │                │             │                │               │
 │──[Upload doc]►│                │             │                │               │
 │               │──[POST /docs]─►│             │                │               │
 │               │  multipart/    │             │                │               │
 │               │  form-data     │──[load()]──►│                │               │
 │               │                │             │──[chunk()]────►│               │
 │               │                │             │  (text split)  │               │
 │               │                │             │──[embed()]────►│               │
 │               │                │             │  (MiniLM)      │               │
 │               │                │             │──[upsert()]───►│               │
 │               │                │             │  (tenant_id    │               │
 │               │                │             │   payload)     │               │
 │               │                │──[save doc]►│────────────────│──────────────►│
 │               │◄──[200 OK]─────│             │                │               │
 │◄──[success]───│                │             │                │               │
```

### Web Search Fallback Flow

```
User         FastAPI       LangGraph     DuckDuckGo        Gemini
 │               │             │               │               │
 │──[query]─────►│             │               │               │
 │               │──[invoke]──►│               │               │
 │               │             │─[call_model]─►│               │
 │               │             │               │──[invoke]────►│
 │               │             │               │◄─[tool_calls  │
 │               │             │◄──────────────│  web_search]──│
 │               │             │─[web_search]─►│               │
 │               │             │               │──[GET lite/]-►│ (DDG)
 │               │             │               │◄─[HTML resp.]-│
 │               │             │◄──[snippets]──│               │
 │               │             │─[final call]─►│──────────────►│
 │               │◄──[response]│◄──────────────│◄──────────────│
 │◄──[response]──│             │               │               │
```

---

## 📁 Project Structure

```
Enterprise-RAG/
├── 📄 README.md                    # This file
├── 📄 .gitignore                   # Git ignore rules
├── 📄 .env                         # Environment variables (NOT committed)
├── 📄 docker-compose.yml           # Infrastructure orchestration
├── 📄 test_backend.py              # Backend integration tests
│
├── 📂 backend/
│   ├── 📄 requirements.txt         # Python dependencies
│   ├── 📂 app/
│   │   ├── 📄 main.py              # FastAPI app entrypoint, DB init, seeding
│   │   │
│   │   ├── 📂 agents/
│   │   │   ├── 📄 graph.py         # LangGraph state machine definition
│   │   │   ├── 📄 tools.py         # Tool definitions: retrieve_documents, web_search
│   │   │   └── 📄 memory.py        # MemorySaver checkpoint config
│   │   │
│   │   ├── 📂 api/
│   │   │   └── 📂 endpoints/
│   │   │       ├── 📄 chat.py      # Chat endpoint, SSE streaming, session management
│   │   │       └── 📄 documents.py # Document upload & listing endpoints
│   │   │
│   │   ├── 📂 core/
│   │   │   ├── 📄 config.py        # Pydantic Settings (env vars)
│   │   │   └── 📄 logging.py       # Structured logging setup
│   │   │
│   │   ├── 📂 db/
│   │   │   └── 📄 session.py       # SQLAlchemy engine + session factory
│   │   │
│   │   ├── 📂 ingestion/
│   │   │   ├── 📄 loaders.py       # Multi-format document loaders
│   │   │   ├── 📄 processor.py     # Text chunking & preprocessing
│   │   │   └── 📄 vector_store.py  # Qdrant client wrapper (HNSW + quantization)
│   │   │
│   │   ├── 📂 models/
│   │   │   ├── 📄 __init__.py      # Model exports
│   │   │   ├── 📄 tenant.py        # Tenant ORM model
│   │   │   ├── 📄 user.py          # User ORM model
│   │   │   ├── 📄 document.py      # Document ORM model
│   │   │   └── 📄 audit_log.py     # AuditLog ORM model (query, response, latency)
│   │   │
│   │   └── 📂 services/
│   │       └── 📄 ...              # Business logic services
│
└── 📂 frontend/
    ├── 📄 index.html               # HTML entrypoint
    ├── 📄 package.json             # Node dependencies & scripts
    ├── 📄 vite.config.ts           # Vite configuration
    ├── 📄 tsconfig.json            # TypeScript config
    │
    └── 📂 src/
        ├── 📄 App.tsx              # Root application component
        ├── 📄 main.tsx             # React DOM entrypoint
        ├── 📄 index.css            # Global styles & design tokens
        │
        └── 📂 components/
            ├── 📂 Chat/            # Chat interface (streaming SSE)
            ├── 📂 KnowledgeBase/   # Document upload & management
            └── 📂 Layout/          # App shell, navigation
```

---

## ⚡ Quick Start

### Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.10+ |
| Node.js | 18+ |
| Docker Desktop | Latest |
| Git | Any |

### Step 1 — Clone the Repository

```bash
git clone https://github.com/your-org/Enterprise-RAG.git
cd Enterprise-RAG
```

### Step 2 — Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# LLM API Keys (at least one required)
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here        # Optional
ANTHROPIC_API_KEY=your_anthropic_api_key_here  # Optional

# Database
POSTGRES_USER=admin
POSTGRES_PASSWORD=your_secure_password
POSTGRES_DB=enterprise_rag
DATABASE_URL=postgresql://admin:your_secure_password@127.0.0.1:5433/enterprise_rag

# Qdrant
QDRANT_URL=http://localhost:6333

# Redis
REDIS_URL=redis://localhost:6379
```

### Step 3 — Start Infrastructure Services

```bash
docker-compose up -d
```

Verify services are running:

```bash
docker ps
# Expected: enterprise-rag-db, enterprise-rag-vector-db, enterprise-rag-redis
```

### Step 4 — Start Backend

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Backend will be available at: **http://localhost:8000**  
API docs (Swagger UI): **http://localhost:8000/api/v1/openapi.json**

### Step 5 — Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend will be available at: **http://localhost:5173**

---

## ⚙️ Configuration

### Environment Variables Reference

| Variable | Required | Default | Description |
|---|---|---|---|
| `GEMINI_API_KEY` | ✅ Yes | — | Google Gemini API key |
| `OPENAI_API_KEY` | ❌ Optional | — | OpenAI API key (alternative LLM) |
| `ANTHROPIC_API_KEY` | ❌ Optional | — | Anthropic Claude key (alternative LLM) |
| `POSTGRES_USER` | ✅ Yes | `admin` | PostgreSQL username |
| `POSTGRES_PASSWORD` | ✅ Yes | `password` | PostgreSQL password |
| `POSTGRES_DB` | ✅ Yes | `enterprise_rag` | PostgreSQL database name |
| `DATABASE_URL` | ❌ Optional | Auto-built | Full PostgreSQL connection string |
| `QDRANT_URL` | ✅ Yes | `http://localhost:6333` | Qdrant server URL |
| `QDRANT_API_KEY` | ❌ Optional | — | Qdrant Cloud API key |
| `REDIS_URL` | ✅ Yes | `redis://localhost:6379` | Redis connection URL |
| `SECRET_KEY` | ✅ Yes | `yoursecretkeyhere` | App secret for signing |
| `API_V1_STR` | ❌ Optional | `/api/v1` | API version prefix |

---

## 📡 API Reference

### Base URL: `http://localhost:8000/api/v1`

#### Chat Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/chat/` | Send a message (streaming or batch) |
| `GET` | `/chat/sessions` | List all sessions for a tenant |
| `GET` | `/chat/sessions/{thread_id}` | Get full chat history for a session |

**POST `/chat/` — Request Body:**

```json
{
  "message": "What is the company's refund policy?",
  "tenant_id": "default-tenant",
  "user_id": "default-user",
  "thread_id": "session-uuid-here",
  "stream": true
}
```

**Streaming Response (SSE events):**

```
data: {"type": "tool_start", "tool": "retrieve_documents"}
data: {"type": "token", "content": "According"}
data: {"type": "token", "content": " to"}
data: {"type": "source_data", "source": {"tool": "retrieve_documents", "content": "..."}}
data: {"type": "final", "latency_ms": 1234.56}
```

#### Document Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/documents/upload` | Upload a document for ingestion |
| `GET` | `/documents/` | List all documents for a tenant |

**POST `/documents/upload` — Multipart Form:**

```
file: <binary file data>
tenant_id: default-tenant
user_id: default-user
```

#### Health & Root Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | API status check |
| `GET` | `/health` | Health probe (for load balancers) |

---

## 🔧 Operations Runbook

### Service Health Checks

```bash
# Check all Docker containers
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# FastAPI health check
curl http://localhost:8000/health

# Qdrant health check
curl http://localhost:6333/healthz

# PostgreSQL connection check
docker exec enterprise-rag-db pg_isready -U admin

# Redis ping
docker exec enterprise-rag-redis redis-cli ping
```

### Common Operations

#### Wipe & Reset Qdrant Vector Store

```bash
cd backend
python wipe_qdrant.py
```

#### Check PostgreSQL Database State

```bash
cd backend
python check_db.py
```

#### List Available LLM Models

```bash
cd backend
python list_gemini_models.py   # List Gemini models
python get_models.py           # List all configured models
```

#### Run Diagnostic Suite

```bash
cd backend
python diagnose_project.py
```

#### Run Backend Tests

```bash
cd backend
pytest test_chat.py -v
python test_backend.py
```

### Logs

```bash
# Backend logs (stdout when running with uvicorn)
# Key log patterns:
# --- Calling Gemini | Tenant: <id> ---
# --- Gemini Responded | Content length: <n> ---
# --- [TURBO SEARCH] Query: <q> ---
# --- Session Saved Successfully | Latency: <ms>ms ---

# Docker service logs
docker logs enterprise-rag-db
docker logs enterprise-rag-vector-db
docker logs enterprise-rag-redis
```

### Scaling & Restart

```bash
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart qdrant

# Stop everything
docker-compose down

# Clean start (removes volumes — will DELETE all data)
docker-compose down -v && docker-compose up -d
```

### Database Migrations

The schema is auto-created via `SQLAlchemy` on startup. For manual migration using Alembic:

```bash
cd backend
alembic revision --autogenerate -m "describe your change"
alembic upgrade head
```

### Performance Tuning

| Setting | File | Description |
|---|---|---|
| Qdrant HNSW `m=32` | `vector_store.py` | Higher = better recall, more RAM |
| Qdrant `ef_construct=200` | `vector_store.py` | Higher = better index quality |
| INT8 Quantization | `vector_store.py` | 4x memory reduction with rescoring |
| Retrieval `limit=5` | `tools.py` | Number of chunks retrieved per query |
| Search `oversampling=2.0` | `vector_store.py` | Rescoring candidates multiplier |

---

## 🔒 Security

### Current Posture

| Area | Status | Notes |
|---|---|---|
| **CORS** | ⚠️ Permissive | `allow_origins=["*"]` — restrict in production |
| **Auth** | ⚠️ Basic | Tenant/user IDs passed in request body |
| **API Keys** | ✅ Env vars | Loaded from `.env`, not hardcoded |
| **Tenant Isolation** | ✅ Vector level | Qdrant payload filter enforces isolation |
| **Audit Logs** | ✅ Enabled | Every query + response logged to DB |
| **DB Credentials** | ⚠️ Default | Change before production deployment |

### Production Hardening Checklist

- [ ] Replace `allow_origins=["*"]` with specific frontend domain
- [ ] Implement JWT authentication middleware
- [ ] Rotate `SECRET_KEY` to a cryptographically random value
- [ ] Change default `POSTGRES_USER/PASSWORD`
- [ ] Enable Qdrant API key authentication
- [ ] Enable TLS/HTTPS with a reverse proxy (Nginx/Traefik)
- [ ] Store secrets in a vault (AWS Secrets Manager, HashiCorp Vault)
- [ ] Set up rate limiting on API endpoints
- [ ] Configure log aggregation (DataDog, ELK stack)

---

## 🤝 Contributing

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/your-feature-name`
3. **Commit** your changes: `git commit -m 'feat: add your feature'`
4. **Push** to the branch: `git push origin feature/your-feature-name`
5. **Open** a Pull Request

### Commit Convention

```
feat:     New feature
fix:      Bug fix
docs:     Documentation changes
chore:    Maintenance tasks
refactor: Code refactoring
test:     Adding or updating tests
perf:     Performance improvements
```

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with ❤️ using LangGraph, Gemini 2.0, Qdrant, FastAPI & React**

⭐ Star this repo if you find it useful!

</div>
