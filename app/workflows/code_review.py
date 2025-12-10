import re
from typing import Any, Dict, List

from ..engine.graph_engine import WorkflowEngine
from ..models.graph_models import NodeModel, EdgeModel, ConditionModel, State


def register_code_review_nodes(engine: WorkflowEngine) -> None:
    """
    Register node functions for the Code Review Mini-Agent.
    """

    async def extract_functions(state: State, tools) -> State:
        """Extract python functions using a simple regex."""
        code = state.get("code", "")
        if not isinstance(code, str):
            code = str(code)

        pattern = r"def\s+\w+\s*\("
        matches = list(re.finditer(pattern, code))

        functions: List[str] = []
        for i, match in enumerate(matches):
            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(code)
            functions.append(code[start:end].strip())

        state["functions"] = functions
        state["function_count"] = len(functions)
        return state

    def check_complexity(state: State, tools) -> State:
        """Check function complexity using registered tool."""
        functions = state.get("functions", [])
        analyze_complexity = tools.get("analyze_complexity")
        metrics: Dict[str, Any] = analyze_complexity(functions)
        state.update(metrics)
        return state

    def detect_issues(state: State, tools) -> State:
        """Detect code smells."""
        code = state.get("code", "")
        detect_smells = tools.get("detect_smells")
        issues_info: Dict[str, Any] = detect_smells(code)
        state.update(issues_info)
        return state

    def suggest_improvements(state: State, tools) -> State:
        """Suggest improvements + compute quality score."""
        suggestions: List[str] = []

        avg_complexity = state.get("average_complexity", 0.0)
        issue_count = state.get("issue_count", 0)
        function_count = state.get("function_count", 0)

        if function_count == 0:
            suggestions.append("No functions detected. Add valid Python code.")

        if avg_complexity > 10:
            suggestions.append("Split long functions into smaller ones.")

        if issue_count > 0:
            suggestions.append("Remove TODO/FIXME and fix long lines.")

        # scoring
        base_score = 100
        penalty = avg_complexity * 2 + issue_count * 5
        quality_score = max(0.0, base_score - penalty)

        state["quality_score"] = quality_score
        state["suggestions"] = suggestions

        return state

    # Register these node functions with the engine
    engine.register_node("extract_functions", extract_functions)
    engine.register_node("check_complexity", check_complexity)
    engine.register_node("detect_issues", detect_issues)
    engine.register_node("suggest_improvements", suggest_improvements)


def setup_code_review_workflow(engine: WorkflowEngine) -> str:
    """
    Build the directed graph for the code-review workflow.

    FINAL FIX:
    Removed looping edge to avoid infinite loop.
    """

    register_code_review_nodes(engine)

    nodes = {
        "extract": NodeModel(id="extract", func_name="extract_functions"),
        "complexity": NodeModel(id="complexity", func_name="check_complexity"),
        "issues": NodeModel(id="issues", func_name="detect_issues"),
        "suggest": NodeModel(id="suggest", func_name="suggest_improvements"),
    }

    # NO LOOP — safe, clean execution path
    edges = [
        EdgeModel(source="extract", target="complexity"),
        EdgeModel(source="complexity", target="issues"),
        EdgeModel(source="issues", target="suggest"),
    ]

    return engine.create_graph(
        nodes=nodes,
        edges=edges,
        start_node="extract",
    )
