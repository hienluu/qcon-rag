"""The search is warmed at startup. No network."""
import ask
import llm
import sessions as S


def test_warming_the_search_calls_no_model(monkeypatch):
    def model(*a, **k):
        raise AssertionError("called a model")
    monkeypatch.setattr(llm, "stream", model)
    monkeypatch.setattr(llm, "generate", model)
    recs, n = {r["id"]: r for r in S.load()}, []

    class Engine:
        sessions = recs

        def retrieve(self, *a, **k):
            n.append(1)
            return {"selected": [{"session_id": i, "chunk_type": "abstract"} for i in list(recs)[:12]]}
    ask.Asker(Engine()).warm_search()
    assert n == [1]
