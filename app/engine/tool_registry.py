from typing import Any, Callable, Dict, List


class ToolRegistry:
    """
    Simple tool registry: name -> callable
    Tools are plain Python functions (sync).
    """

    def __init__(self) -> None:
        self._tools: Dict[str, Callable[..., Any]] = {}

    def register(self, name: str, func: Callable[..., Any]) -> None:
        self._tools[name] = func

    def get(self, name: str) -> Callable[..., Any]:
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' is not registered")
        return self._tools[name]

    def list_tools(self) -> List[str]:
        return list(self._tools.keys())


# --------- Example tools for Code Review workflow ---------


def analyze_complexity(functions: List[str]) -> Dict[str, Any]:
    """
    Very naive complexity estimator:
    - Complexity ~ number of lines per function.
    """
    if not functions:
        return {
            "average_complexity": 0.0,
            "max_function_length": 0,
        }

    lengths = [len(f.splitlines()) for f in functions]
    avg = sum(lengths) / len(lengths)
    return {
        "average_complexity": avg,
        "max_function_length": max(lengths),
    }


def detect_smells(code: str) -> Dict[str, Any]:
    """
    Simple code smell detector:
    - TODO / FIXME comments
    - Very long lines
    """
    issues = []
    lines = code.splitlines()

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if "TODO" in line or "FIXME" in line:
            issues.append(
                {"line": idx, "type": "todo", "message": "Contains TODO/FIXME.", "text": stripped}
            )
        if len(line) > 120:
            issues.append(
                {"line": idx, "type": "long_line", "message": "Line longer than 120 chars.", "text": stripped}
            )

    return {
        "issues": issues,
        "issue_count": len(issues),
    }
