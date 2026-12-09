# AI Engineering Assistant 🚀

A full-stack multi-agent AI platform built using **FastAPI, React, Node.js, MCP tools, local LLMs (Ollama), FAISS vector search, caching, memory, and observability dashboards**.

## Features

* Multi-agent orchestration (Planner / Retrieval / Tool / Reviewer / Final)
* MCP tool integrations
* Local LLM using Ollama (`Qwen2.5:1.5b` (or) 'phi3')
* FAISS vector RAG search
* Persistent memory
* Metrics dashboard
* Smart response caching
* React frontend
* Node.js gateway
* FastAPI backend

---

## Architecture

Frontend (React :5173)
↓
Node Gateway (:3001)
↓
FastAPI AI Backend (:8001)
↓
MCP Server (:8100)

---

## Ports

| Service         | Port |
| --------------- | ---- |
| React Frontend  | 5173 |
| Node Gateway    | 3001 |
| FastAPI Backend | 8001 |
| MCP Server      | 8100 |

---

## Prerequisites

* Python 3.11+
* Node.js 20+
* Ollama installed

Install Ollama:

```bash
brew install ollama
ollama serve
ollama pull Qwen2.5:1.5b
```

---

## Setup

### 1. Backend

```bash
cd backend-fastapi
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --port 8001
```

### 2. MCP Server

```bash
cd mcp-server
pip install -r requirements.txt
uvicorn app:app --port 8100
```

### 3. Node Gateway

```bash
cd gateway-node
npm install
node server.js
```

### 4. React Frontend

```bash
cd frontend-react
npm install
npm run dev
```

Open:

```text
http://localhost:5173
```

---

## Dashboard

Tracks:

* total requests
* avg response time
* cache hits
* recent runs

---

## Example Query

```text
find login auth issues and fixes
```

---

## CI/CD

GitHub Actions runs:

* Python dependency install
* Syntax checks
* Node install checks

---

## Project Highlights

* Built multi-agent AI platform with full-stack architecture
* Reduced repeated query latency from 32s to 0s via smart caching
* Integrated local LLM + vector RAG + observability dashboard
