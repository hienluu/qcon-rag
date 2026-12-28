"""Empty places in the schedule are not offered as talks on a topic. No network."""
import ask
import llm
import sessions as S


def test_slots_are_the_sessions_with_nothing_to_learn_from():
    slots = [r for r in S.load() if S.is_slot(r)]
    assert len(slots) == 21
    assert not any(r.get("speakers") for r in slots)
    assert not S.is_slot({"title": "Unconference lessons", "speakers": [{"name": "A"}], "abstract": ""})
    assert not S.is_slot({"title": "Panel: AI", "speakers": [], "abstract": "word " * 40})


def test_topic_evidence_skips_slots_and_is_refilled():
    recs = {r["id"]: r for r in S.load()}
    slots = [i for i, r in recs.items() if S.is_slot(r)]
    talks = [i for i in recs if i not in slots]

    class Engine:
        sessions = recs

        def retrieve(self, *a, **k):
            return {"selected": [{"session_id": i, "chunk_type": "abstract"} for i in slots[:20] + talks[:16]]}
    found = next(e for e in ask.Asker(Engine())._landscape("Who should I vote for?", None, "architect")
                 if e.get("stage") == "found")
    assert found["evidence"] == talks[:ask.EVIDENCE]


def test_lookups_still_find_slots():
    assert any(S.is_slot(S.get(s["id"])) if hasattr(S, "get") else "nconference" in s["title"]
               for s in S.filter_sessions(conference="london-2026")["sessions"])
