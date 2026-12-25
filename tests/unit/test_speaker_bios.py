"""Speaker bios are searchable, so whoever writes the answer must see them. No network."""
from __future__ import annotations

import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import answer  # noqa: E402
import ask  # noqa: E402
from engine import RagEngine  # noqa: E402

REC = {"title": "T", "kind": "presentation", "conference": "QCon", "year": 2026,
       "url": "u", "abstract": "About caches.",
       "speakers": [{"name": "Ann", "tagline": "CTO @Acme", "bio": "Built\n twemproxy."},
                    {"name": "Bo", "tagline": None, "bio": None}]}


@pytest.mark.parametrize("text", [answer.render_session(REC, 1),
                                  RagEngine.render_session(None, REC, 1)])
def test_context_has_tagline_and_bio(text):
    assert "Ann — CTO @Acme" in text and "Bio: Built twemproxy." in text and "Bo" in text


def test_atlas_shows_a_bio_only_when_it_matched():
    assert "twemproxy" in ask._block(1, REC, None, bio=True)
    assert "twemproxy" not in ask._block(1, REC, None)


@pytest.mark.parametrize("q", ["Which speaker works at Zillow?", "Who's speaking from Zillow?",
                               "Which speaker's company was acquired by Etsy?",
                               "Who works at Netflix?", "Any speakers from Uber?"])
def test_speaker_questions_go_to_the_lookup_agent(q):
    assert ask.route(q) == "lookup"


def test_open_questions_still_go_to_synthesis():
    rows = [json.loads(l) for l in (ROOT / "atlas_evalset.jsonl").read_text().splitlines() if l.strip()]
    assert [r["id"] for r in rows if ask.route(r["question"]) != "landscape"] == []
