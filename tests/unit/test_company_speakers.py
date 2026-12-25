"""Which company a speaker works for: exact, over every speaker title. No network."""
from __future__ import annotations

import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

import ask  # noqa: E402
import sessions as S  # noqa: E402

OPENAI = {"Martin Spier", "Vinoth Govindarajan", "Brian Yang", "Mouli Mukherjee", "Nancy Wang", "Jason Zhou"}


def names(company, key="speakers", conf=None):
    return {p["name"] for p in S.speakers_by_company(company, conf)[key]}


@pytest.mark.parametrize("spelling", ["OpenAI", "openai", "Open AI", "@OpenAI"])
def test_finds_everyone_at_a_company(spelling):
    assert names(spelling) == OPENAI


def test_conference_filter():
    assert names("OpenAI", conf="NYC") == {"Nancy Wang", "Jason Zhou"}
    assert S.speakers_by_company("OpenAI", "london-2026")["total"] == 0


@pytest.mark.parametrize("company", ["Netflix", "Google", "Meta", "LinkedIn", "DoorDash", "Datadog"])
def test_agrees_with_a_plain_text_count(company):
    """An independent, cruder reading of the same titles."""
    plain = {s["name"] for r in S.load() for s in r["speakers"]
             if f"@{company.lower()}" in (s.get("tagline") or "").lower().split("previously")[0]}
    assert names(company) == plain


def test_former_employers_are_kept_apart():
    assert "Khawaja Shams" in names("Amazon", "former") and "Khawaja Shams" not in names("Amazon")
    assert "Jyothi Nookula" in names("Meta", "former") and "Jyothi Nookula" not in names("Meta")


def test_title_that_only_mentions_a_company():
    assert "Hannes Hapke" in names("Google", "title_mentions")


@pytest.mark.parametrize("tagline,now,past", [
    ("CTO @A, Previously @B and @C", ["A"], ["B", "C"]),
    ("Engineer at Sonar", ["Sonar"], []),
    ("Leader, Ex-Netflix", [], []),
    ("Director | Former @X | Speaker @Y", ["Y"], ["X"]),
    ("Physics @CERN @ETH Z\u00fcrich", ["CERN", "ETH Z\u00fcrich"], []),
    ("Executive @Acme Leading Data", ["Acme"], []),
    (None, [], [])])
def test_titles(tagline, now, past):
    a, b = S._split_title(tagline)
    assert (S._employers(a), S._employers(b)) == (now, past)


def test_no_match_suggests_a_name():
    r = S.speakers_by_company("opeai")
    assert r["total"] == 0 and r["did_you_mean"] == ["OpenAI"]
    assert "Netflix" in S.speakers_by_company("netfilx")["did_you_mean"]
    assert any("JPMorganChase" in c for c in S.speakers_by_company("JPMorgan")["did_you_mean"])
    assert not any(S.speakers_by_company("Stripe")[k] for k in ("speakers", "title_mentions"))


def test_results_carry_job_titles():
    row = S.filter_sessions(speaker="Jason Zhou")["sessions"][0]
    assert "@OpenAI" in row["speaker_titles"][0]


@pytest.mark.parametrize("q,want", [
    ("any speakers from opeai?", "lookup"), ("Is anyone from OpenAI speaking?", "lookup"),
    ("Is Netflix presenting?", "lookup"), ("any talks by Google?", "lookup"),
    ("How do engineers at Netflix cut inference cost?", "landscape"),
    ("Is anyone speaking about evals?", "landscape")])
def test_routing(q, want):
    assert ask.route(q) == want


def test_one_company_under_several_names_counts_once():
    names = {c["company"]: c["speakers"] for c in S.rank_companies()["companies"]}
    assert names["Nubank"] == 3 and names["Walmart"] == 2 and names["Yugabyte"] == 2
    assert not {"Nu", "YugabyteDB", "Tesco PLC", "KubeCon", 'Scale"', "Scale"} & set(names)
    assert S.speakers_by_company("Nubank")["total"] == 3


def test_conference_counts_follow_the_title_used_there():
    for c in S.rank_companies()["companies"]:
        n = {}
        for p in S.speakers_by_company(c["company"])["speakers"]:
            for conf in {s["conference"] for s in p["sessions"]}:
                n[conf] = n.get(conf, 0) + 1
        assert n == c["conferences"], c["company"]
