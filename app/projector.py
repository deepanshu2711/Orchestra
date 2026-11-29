# state is never edited directly, it is calculated from a list of events
# NOTE: its role is to turn events into state

from copy import deepcopy
from app.events import RUN_STARTED, STATE_PATCHED, Event


def apply(state:dict,ev:Event) -> dict:
    '''
    apply(state,event) handles one event 
    '''
    if ev.type == RUN_STARTED:
        return deepcopy(ev.payload["input"]) 
    if ev.type == STATE_PATCHED:
        return {**state,**ev.payload["patch"]}
    return state

def fold(events,state:dict | None = None) -> dict:
    '''
    fold(events,state) loops through all events and call apply() for each event and get the updated state
    '''
    state = {} if state is None else deepcopy(state)
    for ev in events:
        state = apply(state,ev)
    return state


def state_at(store, run_id: str, seq: int | None = None) -> dict:
    base_seq, base = store.latest_checkpoint(run_id, upto=seq)
    return fold(store.load(run_id, after=base_seq, upto=seq), base)

