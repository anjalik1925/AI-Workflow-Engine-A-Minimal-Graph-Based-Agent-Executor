from typing import Any, Dict, List, Optional
from pydantic import BaseModel
from enum import Enum

# ----------------------------
# Shared State
# ----------------------------

State = Dict[str, Any]


# ----------------------------
# Condition Model
# ----------------------------

class ConditionModel(BaseModel):
    key: str
    op: str
    value: Any

    def evaluate(self, state: State) -> bool:
        actual = state.get(self.key)

        if actual is None:
            return False

        if self.op == "<":
            return actual < self.value
        if self.op == ">":
            return actual > self.value
        if self.op == "<=":
            return actual <= self.value
        if self.op == ">=":
            return actual >= self.value
        if self.op == "==":
            return actual == self.value
        if self.op == "!=":
            return actual != self.value

        return False


# ----------------------------
# Node Model
# ----------------------------

class NodeModel(BaseModel):
    id: str
    func_name: str


# ----------------------------
# Edge Model
# ----------------------------

class EdgeModel(BaseModel):
    source: str
    target: str
    condition: Optional[ConditionModel] = None


# ----------------------------
# Graph Model
# ----------------------------

class GraphModel(BaseModel):
    id: str
    nodes: Dict[str, NodeModel]
    edges: List[EdgeModel]
    start_node: str


# ----------------------------
# Run Status Enum
# ----------------------------

class RunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


# ----------------------------
# Run Model
# ----------------------------

class RunModel(BaseModel):
    id: str
    graph_id: str
    current_node: Optional[str]
    state: State
    log: List[Any]
    status: RunStatus


# ----------------------------
# API REQUEST/RESPONSE MODELS
# ----------------------------

class CreateGraphRequest(BaseModel):
    nodes: Dict[str, NodeModel]
    edges: List[EdgeModel]
    start_node: str


class CreateGraphResponse(BaseModel):
    graph_id: str


class RunGraphRequest(BaseModel):
    graph_id: str
    initial_state: State


class RunGraphResponse(BaseModel):
    run_id: str
    final_state: State
    log: List[Any]


class RunStateResponse(BaseModel):
    run_id: str
    state: State
    status: RunStatus
