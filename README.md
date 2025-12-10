🚀 AI Workflow Engine — Minimal Agent Graph Executor

A lightweight backend system built using FastAPI, designed to execute agent-style workflows using a custom workflow graph engine.
This is a simplified version of LangGraph, featuring:

🧩 Node-based execution

🔄 Shared mutable state

🔀 Branching & looping

🧰 Tool registry (function plugins)

📜 Execution logs

🤖 Example: Code Review Mini-Agent

✨ Features
🧠 1. Workflow / Graph Engine

Nodes = Python functions

Each node receives & updates a shared state (dict)

Edges define the execution flow:

extract → complexity → issues → suggest → (loop if quality < 80)


Supports:

Branching (state-based conditions)

Looping (cycle edges)

Execution logs (before/after state for every step)

🛠 2. Tool Registry

Tools are simple Python functions registered into the system.

Example:

def analyze_complexity(functions): ...
def detect_smells(code): ...


Nodes access them via:

tools.get("analyze_complexity")

🌐 3. FastAPI Endpoints
Method	Endpoint	Description
POST	/graph/create	Create a workflow graph
POST	/graph/run	Execute a workflow graph
GET	/graph/state/{run_id}	Fetch live/final execution state

extract
Extract all function definitions from the code.

complexity
Calculate complexity metrics for each function.

issues
Detect basic issues such as TODO/FIXME and long lines.

suggest
Generate improvement suggestions.

Compute a quality score.
Loop Condition

If:
quality_score < 80

then the workflow loops back to the issues node.

Otherwise, workflow completes.

Workflow Logic 
extract  
   ↓  
complexity  
   ↓  
issues  
   ↓  
suggest  
   ↺ (if quality_score < 80 → go back to issues)



Node Roles
Node	Task
extract_functions	Extract function blocks from the input code
check_complexity	Assign simple complexity scores
detect_issues	Count TODO/FIXME + long lines
suggest_improvements	Generate suggestions + compute quality score

Engine stops when:

quality_score ≥ 80

▶️ How to Run the Project
1️⃣ Install dependencies
pip install -r requirements.txt

2️⃣ Start FastAPI server
uvicorn app.main:app --reload

3️⃣ Open Swagger UI

👉 http://127.0.0.1:8000/docs

You can test all workflows directly there.

📌 Example API Calls
Create the Code Review Workflow Graph
curl -X POST "http://127.0.0.1:8000/graph/create" \
-H "Content-Type: application/json" \
-d '{"preset": "code_review"}'


Response:

{
  "graph_id": "56d4e44b-b77a-47c1-a18d-d247417df90d"
}

Run the Workflow
curl -X POST "http://127.0.0.1:8000/graph/run" \
-H "Content-Type: application/json" \
-d '{
  "graph_id": "56d4e44b-b77a-47c1-a18d-d247417df90d",
  "initial_state": {
    "code": "def test():\n x = 10\n y = 20\n return x+y"
  }
}'

Fetch Execution State
curl http://127.0.0.1:8000/graph/state/<run_id>

🧪 Running Tests
pytest

🔧 Optional Enhancements (Future Work)

WebSocket endpoint for real-time streaming

Async node execution

Persist graphs/runs in SQLite/Postgres

Visual workflow editor

Dynamic tool loading

Improved validation & error handling
