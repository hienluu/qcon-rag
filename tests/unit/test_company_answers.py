import json
import pathlib

import pytest

import ask
import company_answers as C
import sessions as S


@pytest.mark.parametrize("q", ["any speakers from Baseten?", "Anyone from baseten?", "who works at Baseten?",
                               "Does Baseten have any speakers?", "any speakers from Baseten in New York?",
                               "What are people from Baseten presenting?", "how many speakers are from Baseten?"])
def test_baseten_is_found_without_a_model(q):
    assert ask.route(q) == "lookup"
    t = C.answer(q)["text"]
    assert all(n in t for n in ("Lei Pan", "Ian Carrasco", "Francisco Javier Arceo", "3 speakers from Baseten"))
    assert "omento" not in t


@pytest.mark.parametrize("q", ["which companies have the most speakers?", "What companies are represented at QCon SF?",
                               "how many companies are represented?"])
def test_ranking_lists_every_company(q):
    assert ask.route(q) == "lookup"
    r = C.answer(q)
    conf = "sf-2026" if "SF" in q else None
    assert all(c["company"] in r["text"] for c in S.rank_companies(conf)["companies"])


@pytest.mark.parametrize("q", ["Which companies are speaking about agents?", "What companies are building agent platforms?",
                               "any speakers from Etsy or Zillow?", "speakers from Google talking about security?",
                               "Any speakers from opeai?", "How are teams testing agents?", "who is Salina Wu?",
                               "Which companies spoke in both London and SF?", "any speakers from New York?"])
def test_anything_uncertain_goes_to_the_agent(q):
    assert C.answer(q) is None


def test_open_questions_are_never_caught():
    root = pathlib.Path(__file__).parents[2]
    for line in (root / "atlas_evalset.jsonl").read_text().splitlines():
        assert C.answer(json.loads(line)["question"]) is None


def test_scoped_to_an_event_the_company_was_not_at():
    assert "No speaker at QCon London" in C.answer("any speakers from Baseten?", "london-2026")["text"]


@pytest.mark.parametrize("q", ["Netflix speakers", "netflix speakers?", "How many Netflix speakers are there?",
                               "list all Netflix speakers", "Any Netflix speakers?"])
def test_the_short_form_is_counted_from_the_data(q):
    assert C.answer(q)["text"].startswith("**15 speakers from Netflix**")


def test_the_short_form_keeps_to_the_conference():
    assert C.answer("Netflix speakers at QCon SF")["text"].startswith("**11 speakers from Netflix** at QCon San Francisco")
    assert "No speaker at QCon AI Boston" in C.answer("Netflix speakers", "boston-2026")["text"]


@pytest.mark.parametrize("q", ["keynote speakers", "AI speakers", "women speakers", "all speakers", "speakers", "founder speakers",
                               "how many speakers are there?", "London speakers", "Nonexistent Corp speakers",
                               "Netflix and Google speakers", "who are the speakers", "best speakers"])
def test_other_kinds_of_speakers_are_not_companies(q):
    assert C.answer(q) is None
