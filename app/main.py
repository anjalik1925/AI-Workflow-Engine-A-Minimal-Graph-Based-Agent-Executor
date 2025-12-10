import asyncio

from fastapi import (
    BackgroundTasks,
    FastAPI,
    HTTPException,
    WebSocket,
    WebSocketDisconnect,
)

from .engine import WorkflowEngine
from .models import (
    CreateGraphRequest,
    CreateGraphResponse,
    RunGraphRequest,
    RunGraphResponse,
    RunStateResponse,
    RunStatus,
)
from .tools.code_tools import analyze_complexity, detect_smells

from .workflows import setup_code_review_workflow

app = FastAPI(
    title="Mini Agent Workflow Engine",
    version="0.2.0",
    description="A minimal workflow/graph engine with Code Review example, async runs, and WebSocket logs.",
)

# Create a global engine instance
engine = WorkflowEngine()

# Register tools
engine.tools.register("analyze_complexity", analyze_complexity)
engine.tools.register("detect_smells", detect_smells)

# Create a sample Code Review graph at startup
CODE_REVIEW_GRAPH_ID = setup_code_review_workflow(engine)


@app.post("/graph/create", response_model=CreateGraphResponse)
async def create_graph(request: CreateGraphRequest) -> CreateGraphResponse:
    """
    Create a graph.

    - If request.preset == "code_review", create the preset graph.
    - Else, use provided nodes + edges + start_node.
    """
    if request.preset == "code_review":
        graph_id = setup_code_review_workflow(engine)
        return CreateGraphResponse(graph_id=graph_id)

    if not (request.nodes and request.edges and request.start_node):
        raise HTTPException(
            status_code=400,
            detail="Either 'preset' or 'nodes', 'edges' and 'start_node' must be provided.",
        )

    graph_id = engine.create_graph(
        nodes=request.nodes,
        edges=request.edges,
        start_node=request.start_node,
    )
    return CreateGraphResponse(graph_id=graph_id)


@app.post("/graph/run", response_model=RunGraphResponse)
async def run_graph(
    request: RunGraphRequest,
    background_tasks: BackgroundTasks,
) -> RunGraphResponse:
    """
    Run a graph.

    - If async_run = False (default): run synchronously, wait for completion.
    - If async_run = True: create run, execute in background, return immediately.
    """
    try:
        if request.async_run:
            # Create a run in PENDING state
            run = engine.create_run(request.graph_id, request.initial_state)

            # Schedule background execution
            background_tasks.add_task(engine.execute_run, run.id)

            # Return immediately; state is initial_state, log is empty
            return RunGraphResponse(
                run_id=run.id,
                final_state=run.state,
                log=run.log,
                status=run.status,
            )
        else:
            # Synchronous execution: wait for completion
            run = await engine.run_graph(request.graph_id, request.initial_state)

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return RunGraphResponse(
        run_id=run.id,
        final_state=run.state,
        log=run.log,
        status=run.status,
    )


@app.get("/graph/state/{run_id}", response_model=RunStateResponse)
async def get_graph_state(run_id: str) -> RunStateResponse:
    """
    Get current state and log of an ongoing / finished run.
    """
    try:
        run = engine.get_run(run_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return RunStateResponse(
        run_id=run.id,
        state=run.state,
        status=run.status,
        current_node=run.current_node,
        log=run.log,
    )


@app.websocket("/ws/run/{run_id}")
async def websocket_run_logs(websocket: WebSocket, run_id: str):
    """
    WebSocket endpoint to stream logs step-by-step.

    Client flow:
    - Connect to ws://.../ws/run/{run_id}
    - Receive JSON messages for each new log entry
    - Finally receive a "done" event when the run completes/fails
    """
    await websocket.accept()
    last_index = 0

    try:
        while True:
            try:
                run = engine.get_run(run_id)
            except ValueError:
                await websocket.send_json({"event": "error", "message": "Run not found"})
                break

            # Send new log entries
            new_entries = run.log[last_index:]
            for entry in new_entries:
                await websocket.send_json(
                    {
                        "event": "step",
                        "data": entry,
                        "status": run.status,
                    }
                )
            last_index += len(new_entries)

            # If run finished, send final message and close
            if run.status in (RunStatus.COMPLETED, RunStatus.FAILED):
                await websocket.send_json(
                    {
                        "event": "done",
                        "status": run.status,
                        "final_state": run.state,
                    }
                )
                break

            # Poll every 500ms
            await asyncio.sleep(0.5)
    except WebSocketDisconnect:
        # Client disconnected, just exit
        return
