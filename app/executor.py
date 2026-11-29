from copy import deepcopy
from uuid import uuid4
from types import MappingProxyType
from app.events import EDGE_TAKEN, NODE_FINISHED, NODE_STARTED, RUN_FAILED, RUN_FINISHED, RUN_STARTED, STATE_PATCHED
from app.graph import END, Graph
from app.projector import apply, fold


class Executor:
    def __init__(self,graph:Graph,store,checkpoint_every=10,paranoid=False) -> None:
        self.g =graph.validate()
        self.store,self.every,self.paranoid = store,checkpoint_every,paranoid

    def start(self,inp:dict):
        run_id,state = str(uuid4()),{}
        state = self._emit(run_id, state, RUN_STARTED, payload={
            "graph_id": self.g.id, "graph_version": self.g.version, "input": inp})
        cur = self.g.entry
        try:
            while cur != END:
                state = self._emit(run_id, state, NODE_STARTED, node=cur)
                view = MappingProxyType(deepcopy(state))      
                patch = self.g.nodes[cur](view) or {}
                if patch:
                    state = self._emit(run_id, state, STATE_PATCHED, node=cur,
                                       payload={"patch": patch})
                state = self._emit(run_id, state, NODE_FINISHED, node=cur)
                nxt = self.g.next_node(cur, state)
                if nxt != END and nxt not in self.g.nodes:
                    raise ValueError(f"router at {cur!r} returned unknown node {nxt!r}")
                state = self._emit(run_id, state, EDGE_TAKEN, node=cur, payload={"to": nxt})
                cur = nxt
            self._emit(run_id, state, RUN_FINISHED)
        except Exception as e:
            self._emit(run_id, state, RUN_FAILED, node=cur, payload={"error": repr(e)})
            raise
        return run_id

    def _emit(self,run_id,state,type,node=None,payload=None) -> dict:
        ev = self.store.append(run_id,type,node,payload)
        state = apply(state,ev)
        if ev.seq % self.every == 0:
            self.store.save_checkpoint(run_id,ev.seq,state)
        if self.paranoid:
            assert fold(self.store.load(run_id)) == state, f"projection drift at seq {ev.seq}"
        return state



