"""Exact lookups about the program (roles, companies, repeats) and what is routed to them. No network."""
from __future__ import annotations

import json
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import agent_runner  # noqa: E402
import ask  # noqa: E402
import sessions as S  # noqa: E402


def test_job_titles():
    ctos = {p["name"] for p in S.speakers_by_job_title("CTO")["speakers"]}
    plain = {s["name"] for r in S.load() for s in r["speakers"]
             if re.search(r"\bCTO\b", re.split("previously", s.get("tagline") or "", flags=re.I)[0])}
    assert ctos == plain
    assert "David Lin" not in ctos                      # "Previously CTO @JPMorgan"
    assert S.speakers_by_job_title("CTOs")["total"] == S.speakers_by_job_title("chief technology officer")["total"]


def test_companies_group_their_teams():
    top = {c["company"]: c["speakers"] for c in S.rank_companies()["companies"]}
    assert top["Netflix"] == S.speakers_by_company("Netflix")["total"]
    assert top["Google"] == S.speakers_by_company("Google")["total"]
    assert "Google Cloud" not in top
    assert list(top)[:2] == ["Netflix", "Google"]


def test_people_and_talks_at_two_conferences():
    both = {g["key"] for g in S.aggregate_sessions(group_by="speaker", min_conferences=2)["groups"]}
    seen = {}
    for r in S.load():
        for n in S._speakers(r):
            seen.setdefault(n, set()).add(r["conference_id"])
    assert both == {n for n, c in seen.items() if len(c) > 1}
    assert "Hugo Guerrero" not in both                  # two talks, one conference
    titles = [g["key"] for g in S.aggregate_sessions(group_by="title", min_conferences=2)["groups"]]
    assert len(titles) == 3 and not any("Unconference" in t for t in titles)


def test_words_in_abstracts():
    n = S.aggregate_sessions(text="Kubernetes")["total"]
    assert n > S.aggregate_sessions(topic="Kubernetes")["total"]
    assert S.aggregate_sessions(text="kafkas")["total"] == 0 or S.aggregate_sessions(text="kafka")["total"]
    assert S.aggregate_sessions(text="zzzz")["total"] == 0


def test_tracks_have_no_placeholder():
    g = S.aggregate_sessions(group_by="track")
    assert all(x["key"] != "(none)" for x in g["groups"]) and g["ungrouped"] >= 93


def test_every_fact_question_reaches_the_lookup():
    rows = [json.loads(x) for x in (ROOT / "facts_evalset.jsonl").read_text().splitlines()]
    slow = [r["question"] for r in rows if ask.route(r["question"]) != "lookup" and not r.get("via_fallback")]
    assert slow == []


@pytest.mark.parametrize("q", [
    "How do teams track AI cost?", "What are companies doing about ROI?", "Which companies are using Kafka?",
    "What should CTOs care about?", "What do founders need to know about evals?", "How do control panels work?",
    "How do agents handle multiple events?", "How are teams running agents across multiple sessions?",
    "What metrics track quality in the delivery track record?", "Any talks about Kafka?"])
def test_topic_questions_stay_put(q):
    assert ask.route(q) == "landscape"


def test_atlas_eval_questions_stay_topic_questions():
    rows = [json.loads(x) for x in (ROOT / "atlas_evalset.jsonl").read_text().splitlines()]
    assert [r["question"] for r in rows if ask.route(r["question"]) != "landscape"] == []


# --- the safety net: an uncovered topic answer is checked against the facts
def _asker(monkeypatch, covered, exact):
    a = ask.Asker.__new__(ask.Asker)
    a._cache = {}
    monkeypatch.setattr(a, "_landscape", lambda *_: iter([{"type": "answer", "kind": "landscape", "covered": covered}]))
    monkeypatch.setattr(a, "_lookup", lambda *_: iter([{"type": "answer", "kind": "lookup", "exact_match": exact}]))
    return [e for e in a.ask("How do teams use it?") if e["type"] == "answer"]


@pytest.mark.parametrize("covered,exact,kind", [
    (True, True, "landscape"), (False, True, "lookup"), (False, False, "landscape")])
def test_fallback(monkeypatch, covered, exact, kind):
    got = _asker(monkeypatch, covered, exact)
    assert len(got) == 1 and got[0]["kind"] == kind and "exact_match" not in got[0]


def test_the_uncovered_answer_is_shown_before_the_facts_are_checked(monkeypatch):
    a = ask.Asker.__new__(ask.Asker)
    a._cache = {}
    order = []
    monkeypatch.setattr(a, "_landscape", lambda *_: iter([{"type": "answer", "kind": "landscape", "covered": False}]))

    def lookup(*_):
        order.append("checked")
        yield {"type": "answer", "kind": "lookup", "exact_match": False}
    monkeypatch.setattr(a, "_lookup", lookup)
    for e in a.ask("How do teams use it?"):
        order.append(e.get("part") or e["type"])
    assert order == ["stage", "uncovered", "checked", "answer"]


def test_search_hits_do_not_count_as_an_exact_match():
    assert not agent_runner._found("search_sessions", {}, {"total": 9, "sessions": [1]})
    assert not agent_runner._found("aggregate_sessions", {}, {"total": 295, "groups": []})
    assert not agent_runner._found("aggregate_sessions", {"text": "space"}, {"total": 4})
    assert agent_runner._found("rank_companies", {}, {"total": 3})


def test_mentions_say_where_and_quote_the_abstract():
    out = S.aggregate_sessions(text="Kubernetes")
    recs = [r for r in S.load() if S._mentions(r, "Kubernetes")]
    found = S.mentions([r["id"] for r in recs], ["Kubernetes"])
    assert len(found) == out["total"]
    for r in recs:
        m = found[r["id"]]
        if m["quote"]:
            assert "".join(m["quote"]).strip("…") in " ".join(r["abstract"].split())
            assert m["quote"][1].lower() == "kubernetes" and len("".join(m["quote"])) < 175
        else:
            assert m["where"] == "title" or m["topic"]
    by_title = {r["title"]: found[r["id"]] for r in recs}
    assert by_title["How To Run on Three Clouds at Once, and When Not To"]["where"] == "topic"
    assert by_title["Exploding GPUs"]["strength"] == 2
    assert S.mentions([recs[0]["id"]], ["zzzz"]) == {}
