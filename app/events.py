from dataclasses import dataclass,field
from typing import Any
from datetime import datetime,timezone

RUN_STARTED   = "run.started"
NODE_STARTED  = "node.started"
STATE_PATCHED = "state.patched"
NODE_FINISHED = "node.finished"
EDGE_TAKEN    = "edge.taken"
RUN_FINISHED  = "run.finished"
RUN_FAILED    = "run.failed"

#NOTE: dataclasses is a python decorator that automatically creates common methods for a class such as __init__ , __eq__
@dataclass(frozen=True)
class Event:
    run_id:str
    seq:int
    type:str
    node: str | None = None
    payload: dict[str,Any] = field(default_factory=dict)
    ts: datetime = field(default_factory=lambda:datetime.now(timezone.utc))
