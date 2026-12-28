"""Nearest talks are listed only when something is close. No network."""
from types import SimpleNamespace

import ask
import embeddings

QWEN = "momento/Qwen/Qwen3-Embedding-8B"
RECS = dict.fromkeys("abcde")


def near(best, monkeypatch, model=QWEN, named=()):
    monkeypatch.setattr(embeddings, "CURRENT", SimpleNamespace(model=model))
    r = {"dense": [{"session_id": "slot", "similarity": 0.9}, {"session_id": "a", "similarity": best},
                   *({"session_id": i, "similarity": 0.05} for i in "abcd")]}
    return ask.Asker._nearest(r, RECS, list(named))


def test_listed_only_above_the_cutoff_and_slots_do_not_count(monkeypatch):
    assert near(0.62, monkeypatch) == ["a", "b", "c"]
    assert near(0.55, monkeypatch) == []


def test_talks_by_a_named_speaker_are_always_listed(monkeypatch):
    assert near(0.40, monkeypatch, named=["e"]) == ["e"]
    assert near(0.70, monkeypatch, named=["e"]) == ["e", "a", "b"]


def test_another_embedding_model_has_no_cutoff(monkeypatch):
    assert near(0.10, monkeypatch, model="gemini-embedding-001") == ["a", "b", "c"]
