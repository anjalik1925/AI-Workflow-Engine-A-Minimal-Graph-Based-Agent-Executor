import ast

def analyze_complexity(functions):
    complexities = []
    for fn in functions:
        try:
            tree = ast.parse(fn)
            complexity = sum(1 for _ in ast.walk(tree))
        except Exception:
            complexity = 0
        complexities.append(complexity)

    avg = sum(complexities) / len(complexities) if complexities else 0

    return {
        "complexities": complexities,
        "average_complexity": avg,
    }


def detect_smells(code: str):
    lines = code.splitlines()

    todo_fixme = sum(1 for l in lines if "TODO" in l or "FIXME" in l)
    long_lines = sum(1 for l in lines if len(l) > 120)

    issue_count = todo_fixme + long_lines

    return {
        "todo_fixme_count": todo_fixme,
        "long_line_count": long_lines,
        "issue_count": issue_count,
    }
