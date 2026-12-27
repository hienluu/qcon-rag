"""Topic questions that use a name few talks mention. No network."""
import json
import pathlib

import pytest

import ask
import sessions as S

ROOT = pathlib.Path(__file__).parents[2]
ROWS = [json.loads(x) for x in (ROOT / "name_evalset.jsonl").read_text().splitlines()]


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["term"])
def test_every_talk_with_the_name_is_found(row):
    want = {r["id"] for r in S.load()
            if row["term"] in {w.lower() for w in S._WORD.findall(f"{r.get('title') or ''} {r.get('abstract') or ''}")}}
    assert want and set(S.talks_naming(row["question"])) == want


@pytest.mark.parametrize("q", ["planning my kitchen renovation", "how do teams use computer vision?", "Computer vision at scale?",
                               "paper trails for agents", "how do teams use ray tracing?", "what is QCon SF about?",
                               "How do teams use Kubernetes?"])        # in many talks: ranking handles it
def test_ordinary_words_and_common_names_are_not_rare_names(q):
    assert S.talks_naming(q) == []


def test_open_questions_are_not_changed():
    for line in (ROOT / "atlas_evalset.jsonl").read_text().splitlines():
        assert S.talks_naming(json.loads(line)["question"]) == []


def test_only_the_chosen_conference():
    assert S.talks_naming("What do talks say about SQLite?")
    ids = {c: S.talks_naming("What are teams learning from Kafka?", c) for c in ("london-2026", "sf-2026", "boston-2026")}
    by_id = {r["id"]: r for r in S.load()}
    assert all(S._in_conf(by_id[i], c) for c, x in ids.items() for i in x)


def test_they_take_the_last_places(monkeypatch):
    recs = {r["id"]: r for r in S.load()}
    lite, = S.talks_naming("sqlite?")
    ranked = [i for i in recs if i != lite][:36]

    class Engine:
        sessions = recs

        def retrieve(self, *a, **k):
            return {"selected": [{"session_id": i, "chunk_type": "abstract"} for i in ranked]}
    a = ask.Asker(Engine())
    found = next(e for e in a._landscape("what do talks say about sqlite?", None, "architect") if e.get("stage") == "found")
    assert found["evidence"] == ranked[:ask.EVIDENCE - 1] + [lite]
