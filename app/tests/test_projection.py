from app.graph import END, Graph
from app.executor import Executor
from app.memory import InMemoryStore
from app.projector import fold, state_at


def demo():
    g = Graph("demo")
    g.node("a",lambda s: {"first":1})
    g.node("b",lambda s: {"second": s["first"] + 1})
    g.node("c",lambda s: {"done": True})
    g.edge("a","b")
    g.route("b", lambda s: "c" if s["second"] == 2 else END)
    g.edge("c",END)

    return g.start("a")

def test_state_at_every_seq_equals_fold_of_prefix():
    store = InMemoryStore()
    graph = demo()
    executor = Executor(graph,store,checkpoint_every=3,paranoid=True)
    run_id = executor.start({"x":0})

    events = store.load(run_id)
    for k in range(1, len(events) + 1):
        assert state_at(store, run_id, k) == fold(events[:k])

if __name__ == "__main__":
    test_state_at_every_seq_equals_fold_of_prefix()


