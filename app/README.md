🚀 AI Workflow Engine — Minimal Agent Graph Executor

A lightweight backend system built using FastAPI, designed to execute agent-style workflows using a custom workflow graph engine.
This project implements a simplified version of LangGraph, featuring:

Node-based execution

Shared mutable state

Branching & looping

Tool registry (function plugins)

Execution logs

Example: Code Review Mini-Agent

✨ Features
🧩 1. Workflow / Graph Engine

Nodes = Python functions

Each node receives and updates a shared state dict

Edges define the flow:

extract → complexity → issues → suggest → (loop if quality < 80)


Supports branching (conditions on state values)

Supports looping (cycle edges)

Logs every step (before/after state)

🛠 2. Tool Registry

Tools are simple Python functions registered into the engine, allowing flexible functionality:

def analyze_complexity(functions): ...
def detect_smells(code): ...


Nodes call tools via:

tools.get("analyze_complexity")

🌐 3. FastAPI Endpoints
Method	Endpoint	Description
POST	/graph/create	Create a graph (preset or custom)
POST	/graph/run	Execute a workflow graph
GET	/graph/state/{run_id}	Get live/final execution state
📂 Project Structure
ai-workflow-engine/
│
├── app/
│   ├── main.py
│   ├── api/
│   │   └── graph_routes.py
│   ├── engine/
│   │   ├── graph_engine.py
│   │   ├── tool_registry.py
│   │   └── workflow_state.py
│   ├── workflows/
│   │   └── code_review.py
│   ├── models/
│   │   └── graph_models.py
│   ├── db/
│   │   └── memory_store.py
│
├── tests/
│   └── test_code_review.py
│
├── README.md
└── requirements.txt

🤖 Example Workflow: Code Review Mini-Agent
Workflow Diagram
 ┌────────────┐
 │  extract   │
 └─────┬──────┘
       ▼
 ┌────────────┐
 │ complexity │
 └─────┬──────┘
       ▼
 ┌────────────┐
 │   issues   │
 └─────┬──────┘
       ▼
 ┌───────────────┐
 │  suggest      │
 └─────┬─────────┘
       │ if quality_score < 80
       └───────► loop back to issues

What Each Node Does
Node	Task
extract_functions	Extract function blocks from input code
check_complexity	Assign simple complexity scores
detect_issues	Count TODO/FIXME + long lines
suggest_improvements	Generate suggestions + compute quality score

The engine loops until:

quality_score ≥ 80

▶️ How to Run the Project
1️⃣ Install dependencies
pip install -r requirements.txt

2️⃣ Start FastAPI server
uvicorn app.main:app --reload

3️⃣ Open API docs

👉 http://127.0.0.1:8000/docs

You can test all workflows directly from Swagger UI.

📌 Example API Calls
Create the Code Review Workflow Graph
curl -X POST "http://127.0.0.1:8000/graph/create" \
-H "Content-Type: application/json" \
-d '{"preset": "code_review"}'


Response:

{ "graph_id": "56d4e44b-b77a-47c1-a18d-d247417df90d" }

Run the Workflow
curl -X POST "http://127.0.0.1:8000/graph/run" \
-H "Content-Type: application/json" \
-d '{
  "graph_id": "56d4e44b-b77a-47c1-a18d-d247417df90d",
  "initial_state": {
    "code": "def test():\n    x = 10\n    y = 20\n    return x+y"
  }
}'

Fetch Execution State
curl http://127.0.0.1:8000/graph/state/<run_id>

🧪 Running Tests
pytest

🔧 Optional Enhancements (Future Work)

Add WebSocket endpoint for real-time log streaming

Async node execution (parallel steps)

Persist runs/graphs in SQLite/Postgres

Visual workflow editor

Dynamic tool loading

Better error-handling and validation