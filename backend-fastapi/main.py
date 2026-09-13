from fastapi import FastAPI
from pydantic import BaseModel
from typing import TypedDict, List, Dict
import requests
import ollama
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import json
import os
import time
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AI Engineering Assistant - Agentic")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MEMORY_FILE = os.path.join(BASE_DIR, "memory.json")
METRICS_FILE = os.path.join(BASE_DIR, "metrics.json")
CACHE_FILE = os.path.join(BASE_DIR, "cache.json")
# MEMORY_FILE = "memory.json"

print("BASE_DIR =", BASE_DIR)
print("CACHE_FILE =", CACHE_FILE)
print("METRICS_FILE =", METRICS_FILE)
print("MEMORY_FILE =", MEMORY_FILE)

def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {}

    with open(MEMORY_FILE, "r") as f:
        return json.load(f)


def save_memory(data):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=2)

def memory_agent(state):
    memory = load_memory()

    user = "default_user"

    past = memory.get(user, [])

    state["memory_context"] = past[-3:] if past else []

    return state

def memory_save_agent(state):
    memory = load_memory()

    user = "default_user"

    if user not in memory:
        memory[user] = []

    memory[user].append({
        "query": state["query"],
        "answer": state["answer"]
    })

    memory[user] = memory[user][-10:]

    save_memory(memory)

    return state

# METRICS_FILE = "metrics.json"


def load_metrics():
    if not os.path.exists(METRICS_FILE):
        return []

    with open(METRICS_FILE, "r") as f:
        data = json.load(f)

    if isinstance(data, list):
        return data

    return []


def save_metrics(data):
    with open(METRICS_FILE, "w") as f:
        json.dump(data, f, indent=2)

def log_run(state, duration):
    logs = load_metrics()

    logs.append({
        "cached": state.get("cached", False),
        "timestamp": str(datetime.now()),
        "query": state["query"],
        "tool_count": len(state["tools_used"]),
        "kb_count": len(state["knowledge_results"]),
        "duration_sec": round(duration, 2)
    })

    logs = logs[-100:]

    save_metrics(logs)

# CACHE_FILE = "cache.json"

def load_cache():
    try:
        if not os.path.exists(CACHE_FILE):
            print("CACHE FILE NOT FOUND")
            return {}

        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        print("CACHE RAW DATA =", data)

        if isinstance(data, dict):
            return data

        return {}

    except Exception as e:
        print("CACHE LOAD ERROR =", e)
        return {}

def save_cache(data):
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print("CACHE SAVED OK")

    except Exception as e:
        print("CACHE SAVE ERROR =", e)


embed_model = SentenceTransformer("all-MiniLM-L6-v2")

documents = [
    "Login issues often happen because JWT token expired.",
    "Authentication uses Redis session store.",
    "Database latency may require indexes.",
    "Recent auth middleware update caused failures.",
    "API latency may be caused by downstream services."
]

doc_embeddings = embed_model.encode(documents)
doc_embeddings = np.array(doc_embeddings).astype("float32")

index = faiss.IndexFlatL2(doc_embeddings.shape[1])
index.add(doc_embeddings)

# ------------------------
# Request Model
# ------------------------
class QueryRequest(BaseModel):
    query: str


# ------------------------
# State Model
# ------------------------
class AgentState(TypedDict):
    query: str
    plan: List[str]
    knowledge_results: List[str]
    tools_used: List[Dict]
    answer: str


# ------------------------
# Mock KB
# ------------------------
knowledge_base = {
    "authentication": "JWT tokens + Redis sessions are used.",
    "login": "Login failures often occur due to expired token.",
    "database": "PostgreSQL with indexes recommended.",
}


# ------------------------
# Nodes
# ------------------------
def planner_node(state):
    state["plan"] = [
        "Understand request",
        "Search docs",
        "Use tools if needed",
        "Generate answer"
    ]
    return state

def rag_node(state):
    query_embedding = embed_model.encode([state["query"]])
    query_embedding = np.array(query_embedding).astype("float32")

    k = 3
    distances, indices = index.search(query_embedding, k)

    results = [documents[i] for i in indices[0]]

    state["knowledge_results"] = results
    return state


def tool_node(state):
    query = state["query"].lower()
    tools = []

    try:
        if "login" in query or "bug" in query:
            res = requests.get("http://127.0.0.1:8100/run/get_open_bugs")
            tools.append(res.json())

        if "auth" in query or "code" in query:
            res = requests.get("http://127.0.0.1:8100/run/get_recent_commits")
            tools.append(res.json())

        if "status" in query:
            res = requests.get("http://127.0.0.1:8100/run/get_system_status")
            tools.append(res.json())

    except Exception as e:
        tools.append({
            "tool": "mcp_error",
            "result": str(e)
        })

    state["tools_used"] = tools
    return state


# def response_node(state):
#     tool_lines = []
#
#     for t in state["tools_used"]:
#         result = t["result"]
#
#         if isinstance(result, list):
#             result = ", ".join(result)
#
#         tool_lines.append(f"{t['tool']}: {result}")
#
#     prompt = f"""
#     You are a senior software engineering AI assistant.
#
#     User Query:
#     {state['query']}
#
#     Plan:
#     {chr(10).join(state['plan'])}
#
#     Knowledge:
#     {chr(10).join(state['knowledge_results'])}
#
#     Tools:
#     {chr(10).join(tool_lines)}
#
#     Reviewer Notes:
#     {state['review_notes']}
#
#     Memory Context:
#     {state['memory_context']}
#
#     Provide final professional recommendation.
#     """
#
#     response = ollama.chat(
#         model="qwen2.5:1.5b",
#         messages=[
#             {"role": "user", "content": prompt}
#         ]
#     )
#
#     state["answer"] = response["message"]["content"]
#     return state


def response_node(state):

    tool_lines = []

    for t in state["tools_used"]:
        result = t["result"]

        if isinstance(result, list):
            result = ", ".join(result)

        tool_lines.append(f"{t['tool']}: {result}")

    print("\n========== MCP TOOLS ==========")
    print(state["tools_used"])
    print("================================")

    prompt = f"""
    You are a senior software engineering AI assistant.

    User Query:
    {state['query']}

    Plan:
    {chr(10).join(state['plan'])}

    Knowledge:
    {chr(10).join(state['knowledge_results'])}

    Tools:
    {chr(10).join(tool_lines)}

    Reviewer Notes:
    {state['review_notes']}

    Memory Context:
    {state['memory_context']}

    Use the tool results as authoritative information.

    Answer the user's question directly.

    Rules:
    - Do not invent facts.
    - Do not invent bug IDs, commit IDs, tools, or results.
    - Do not mention information that is not supported by the Knowledge or Tools sections.
    - If a tool result directly answers the question, use that result.
    - Do not provide unrelated recommendations.
    - Keep the answer concise and professional.
    """

    response = ollama.chat(
        model="qwen2.5:1.5b",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    state["answer"] = response["message"]["content"]

    return state
# ------------------------
# Manual Graph Runner
# ------------------------

def run_graph(query):
    start = time.time()

    cache = load_cache()
    key = query.strip().lower()

    print("CACHE KEY =", key)
    print("CACHE CONTENT KEYS =", list(cache.keys()))

    # CACHE HIT
    if key in cache:
        state = {
            "query": query,
            "answer": cache[key],
            "cached": True,
            "plan": [],
            "knowledge_results": [],
            "tools_used": [],
            "review_notes": "",
            "memory_context": []
        }

        duration = time.time() - start
        log_run(state, duration)

        return state

    # CACHE MISS
    state = {
        "query": query,
        "plan": [],
        "knowledge_results": [],
        "tools_used": [],
        "review_notes": "",
        "memory_context": [],
        "answer": "",
        "cached": False
    }

    state = memory_agent(state)
    state = planner_agent(state)
    state = research_agent(state)
    state = tool_agent(state)
    state = reviewer_agent(state)
    state = final_agent(state)
    state = memory_save_agent(state)

    cache[key] = state["answer"]
    save_cache(cache)

    duration = time.time() - start
    log_run(state, duration)

    return state

def planner_agent(state):
    state["plan"] = [
        "Understand problem",
        "Search internal docs",
        "Check tools",
        "Validate findings",
        "Provide solution"
    ]
    return state


def research_agent(state):
    return rag_node(state)


def tool_agent(state):
    return tool_node(state)


def reviewer_agent(state):
    notes = []

    if not state["knowledge_results"]:
        notes.append("No internal docs found.")

    if not state["tools_used"]:
        notes.append("No tools triggered.")

    if not notes:
        notes.append("Sufficient evidence collected.")

    state["review_notes"] = " ".join(notes)
    return state


def final_agent(state):
    return response_node(state)


# ------------------------
# API
# ------------------------
@app.post("/ask")
def ask_ai(request: QueryRequest):
    result = run_graph(request.query)
    return result

@app.get("/metrics")
def get_metrics():
    logs = load_metrics()

    total = len(logs)

    avg = round(
        sum(x["duration_sec"] for x in logs) / total, 2
    ) if total else 0

    return {
        "total_requests": total,
        "avg_response_time_sec": avg,
        "recent_runs": logs[-10:]
    }