from typing import Dict, Any, Optional
from pydantic import BaseModel

class CreateGraphRequest(BaseModel):
    preset: Optional[str] = None
    nodes: Optional[Dict[str, Any]] = None
    edges: Optional[list] = None
    start_node: Optional[str] = None

class CreateGraphResponse(BaseModel):
    graph_id: str

class RunGraphRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]
    async_run: bool = False

class RunGraphResponse(BaseModel):
    run_id: str
    final_state: Dict[str, Any]
    log: list
    status: str

class RunStateResponse(BaseModel):
    run_id: str
    state: Dict[str, Any]
    status: str
    current_node: Optional[str]
    log: list
