import inspect
from typing import Any, Awaitable, Callable, Dict, Optional
from uuid import uuid4

from app.models.graph_models import (
    GraphModel,
    RunModel,
    RunStatus,
    State,
    EdgeModel,
)

from app.engine.tool_registry import ToolRegistry


NodeCallable = Callable[[State, ToolRegistry], Awaitable[State] | State]


class WorkflowEngine:
    """
    In-memory workflow engine:
    - Graph storage
    - Run storage
    - Node registry
    - Tool registry
    """

    def __init__(self) -> None:
        self.graphs: Dict[str, GraphModel] = {}
        self.runs: Dict[str, RunModel] = {}
        self.node_registry: Dict[str, NodeCallable] = {}
        self.tools = ToolRegistry()

    # --------- Node registry ---------

    def register_node(self, name: str, func: NodeCallable) -> None:
        self.node_registry[name] = func

    # --------- Graph management ---------

    def create_graph(
        self,
        nodes: Dict[str, Any],  # expects Dict[str, NodeModel]
        edges: list[EdgeModel],
        start_node: str,
    ) -> str:
        graph_id = str(uuid4())
        graph = GraphModel(
            id=graph_id,
            nodes=nodes,
            edges=edges,
            start_node=start_node,
        )
        self.graphs[graph_id] = graph
        return graph_id

    def get_graph(self, graph_id: str) -> GraphModel:
        graph = self.graphs.get(graph_id)
        if not graph:
            raise ValueError(f"Graph '{graph_id}' not found")
        return graph

    # --------- Run lifecycle ---------

    def create_run(self, graph_id: str, initial_state: State) -> RunModel:
        graph = self.get_graph(graph_id)

        run_id = str(uuid4())
        run = RunModel(
            id=run_id,
            graph_id=graph_id,
            current_node=graph.start_node,
            state=initial_state.copy(),
            log=[],
            status=RunStatus.PENDING,
        )
        self.runs[run_id] = run
        return run

    def get_run(self, run_id: str) -> RunModel:
        run = self.runs.get(run_id)
        if not run:
            raise ValueError(f"Run '{run_id}' not found")
        return run

    async def execute_run(self, run_id: str) -> RunModel:
        run = self.get_run(run_id)
        graph = self.get_graph(run.graph_id)

        if run.status not in (RunStatus.PENDING, RunStatus.RUNNING):
            return run

        run.status = RunStatus.RUNNING

        try:
            while run.current_node is not None:

                node_id = run.current_node
                node = graph.nodes.get(node_id)

                if not node:
                    raise ValueError(f"Node '{node_id}' not found in graph")

                fn = self.node_registry.get(node.func_name)

                if not fn:
                    raise ValueError(f"Node function '{node.func_name}' not registered")

                before_state = run.state.copy()

                # Call synchronous or async node function
                result = fn(run.state, self.tools)
                if inspect.isawaitable(result):
                    new_state = await result
                else:
                    new_state = result

                if not isinstance(new_state, dict):
                    raise ValueError("Node function must return a dict (state)")

                run.state = new_state

                run.log.append(
                    {
                        "node": node_id,
                        "func": node.func_name,
                        "before": before_state,
                        "after": new_state,
                    }
                )

                # Determine next node
                next_node = self._get_next_node(graph, run.state, node_id)
                run.current_node = next_node

            run.status = RunStatus.COMPLETED

        except Exception as e:
            run.status = RunStatus.FAILED
            run.log.append({"error": str(e)})

        return run

    async def run_graph(self, graph_id: str, initial_state: State) -> RunModel:
        run = self.create_run(graph_id, initial_state)
        return await self.execute_run(run.id)

    # --------- Edge traversal ---------

    def _get_next_node(
        self, graph: GraphModel, state: State, current_node_id: str
    ) -> Optional[str]:

        candidates = [e for e in graph.edges if e.source == current_node_id]

        for edge in candidates:
            if edge.condition is None or edge.condition.evaluate(state):
                return edge.target

        return None  # End of workflow
