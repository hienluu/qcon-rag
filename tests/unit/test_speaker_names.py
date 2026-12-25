"""Questions about a person reach the exact speaker lookup. No network."""
from __future__ import annotations

import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import ask  # noqa: E402
import sessions as S  # noqa: E402

NAMES = sorted({n for r in S.load() for n in S._speakers(r)})


@pytest.mark.parametrize("form", ["who is {}?", "Who's {}?", "tell me about {}", "{}", "what does {} talk about?"])
def test_every_speaker_can_be_asked_about(form):
    assert [n for n in NAMES if ask.route(form.format(n)) != "lookup"] == []


def test_every_speaker_is_found_by_the_lookup():
    for n in NAMES:
        want = {r["id"] for r in S.load() if n in S._speakers(r)}
        got = {s["id"] for s in S.filter_sessions(speaker=n)["sessions"]}
        assert want <= got, n
        assert n in S.names_in(f"What does {n} say about scaling?"), n


@pytest.mark.parametrize("typed,name", [
    ("Selina Wu", "Salina Wu"), ("Jason Zhu", "Jason Zhou"), ("Martin Klepman", "Martin Kleppmann")])
def test_misspelled_names(typed, name):
    assert ask.route(f"who is {typed}?") == "lookup"
    r = S.filter_sessions(speaker=typed)
    assert r["total"] == 0 and r["did_you_mean"][0] == name


@pytest.mark.parametrize("typed", ["Birgitta Bockeler", "birgitta böckeler", "Clara Cabanes", "Nina Thigpen", "Luna Luo"])
def test_accents_and_short_forms(typed):
    assert S.filter_sessions(speaker=typed)["total"] >= 1
    assert S.names_in(f"what does {typed}'s talk say?")


@pytest.mark.parametrize("q", [
    "What does Martin Kleppmann say about local-first?", "who is responsible for AI code quality?",
    "who is using Kafka?", "tell me about agent memory", "tell me about evals", "what is AX?", "Kubernetes",
    "Who owns production when everyone can code?", "platform engineering", "what are agents?"])
def test_topic_questions_stay_topic_questions(q):
    assert ask.route(q) == "landscape"


def test_unknown_person_gets_an_exact_no():
    assert ask.route("Who is John Smithson?") == "lookup"
    assert S.filter_sessions(speaker="John Smithson")["total"] == 0


def test_surname_alone():
    assert ask.route("who is Kleppmann?") == "lookup"


def test_lookup_says_who_someone_is():
    s = S.filter_sessions(speaker="Salina Wu")["sessions"][0]
    assert "@Pinterest" in s["speaker_titles"][0] and s["abstract"]
    assert S.filter_sessions(speaker="Martin Spier")["sessions"][0]["speaker_bios"]["Martin Spier"]


def test_pronouns_come_from_the_bio_or_not_at_all():
    assert "Pronouns" in S.filter_sessions(speaker="Salina Wu")["note"]
    assert "note" not in S.filter_sessions(speaker="Zhou Yu")      # the bio says "she"


def test_eval_questions_name_no_one_by_accident():
    for f in ("evalset.jsonl", "atlas_evalset.jsonl"):
        for line in (ROOT / f).read_text().splitlines():
            q = json.loads(line)["question"]
            assert not S.is_person_question(q) and not [n for n in S.names_in(q) if n.lower() not in q.lower()], q
