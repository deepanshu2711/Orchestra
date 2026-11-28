#NOTE: this is where events live (list of events per run)

from copy import deepcopy
from collections import defaultdict
from app.events import Event


class InMemoryStore:
    def __init__(self) -> None:
        self.events:dict[str,list[Event]] = defaultdict(list)
        self.checkpoints: dict[str,dict[int,dict]] =defaultdict(dict)

    def append(self,run_id,type,node=None,payload=None) -> Event:
        # NOTE: log is a new variable name, but it does not hold a new list. It points at the same list that self.events[run_id] points at, so appending to log also adds to self.events[run_id].
        log = self.events[run_id]
        ev = Event(run_id,len(log)+1,type,node,payload or {})
        log.append(ev)
        return ev

    def load(self,run_id,after=0,upto=None) -> list[Event]:
        return [e for e in self.events[run_id]
                if e.seq > after and (upto is None or e.seq <= upto)]

    def save_checkpoint(self, run_id, seq, state):
        self.checkpoints[run_id][seq] = deepcopy(state)

    def latest_checkpoint(self, run_id, upto=None) -> tuple[int, dict]:
        seqs = [s for s in self.checkpoints[run_id] if upto is None or s <= upto]
        if not seqs:
            return 0, {}
        s = max(seqs)
        return s, deepcopy(self.checkpoints[run_id][s])
