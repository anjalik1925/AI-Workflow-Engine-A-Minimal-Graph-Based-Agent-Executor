from typing import Dict, Any
from copy import deepcopy

class WorkflowState:
    """
    Utility class for managing workflow state.
    Helps make the engine more extensible and clean.
    """

    @staticmethod
    def clone(state: Dict[str, Any]) -> Dict[str, Any]:
        """Returns a deep copy of the workflow state."""
        return deepcopy(state)

    @staticmethod
    def merge(base: Dict[str, Any], updates: Dict[str, Any]) -> Dict[str, Any]:
        """Merge new values into the base workflow state."""
        merged = deepcopy(base)
        merged.update(updates)
        return merged

    @staticmethod
    def ensure_key(state: Dict[str, Any], key: str, default_value: Any) -> None:
        """Ensure a key exists in state, if not assign default."""
        if key not in state:
            state[key] = default_value

    @staticmethod
    def validate(state: Dict[str, Any]) -> bool:
        """
        Validate the state at each step.
        Extend with real checks if needed.
        """
        return True  # For now, always valid
