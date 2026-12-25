import json

import ask
import public
import sessions as S
import starters


def test_every_suggestion_has_a_current_reviewed_answer():
    got = {(q, lens): a for q, lens, a in starters.load()}
    assert set(got) == set(starters.wanted())
    ids = {r["id"] for r in S.load()}
    for (q, lens), a in got.items():
        assert a["question"] == q and a["prepared"] and a.get("covered") is not False
        assert a["kind"] == ask.route(q)
        if a["kind"] == "landscape":
            assert a["lens"] == lens and a["approaches"]
        assert "momento" not in json.dumps(a) and "Quorvex" not in json.dumps(a)
        assert set(a.get("sessions") or a.get("evidence") or []) <= ids


def test_stale_answers_are_not_served(monkeypatch):
    monkeypatch.setattr(starters, "stamp", lambda: "something else")
    assert starters.load() == []


def test_prepared_answers_win_and_stay():
    c = public.AnswerCache(size=1)
    k = c.key("Any  speakers from OpenAI?", None, "staff")
    c.prepared = {k: {"text": "prepared"}}
    c.put(k, {"text": "new"}), c.put("x", {}), c.put("y", {})
    assert c.get(c.key("any speakers from openai?", None, "staff"))["text"] == "prepared"


def test_grouped_counts_say_what_they_count():
    g = S.aggregate_sessions(group_by="speaker", min_conferences=2)
    assert g["total_counts"] == "sessions" and g["n_groups"] == 14
    assert g["distinct_speakers"] == len({n for r in S.load() for n in S._speakers(r)})


def test_lookup_agent_loads_once_even_when_asked_for_twice_at_once(monkeypatch):
    import threading
    import time

    import agent_runner
    loads = []
    monkeypatch.setattr(agent_runner.AgentRunner, "load", lambda self: (time.sleep(0.05), loads.append(1)))
    a = ask.Asker(engine=None)
    got = []
    ts = [threading.Thread(target=lambda: got.append(a.warm_lookup())) for _ in range(4)]
    [t.start() for t in ts], [t.join() for t in ts]
    assert len(loads) == 1 and len({id(x) for x in got}) == 1
