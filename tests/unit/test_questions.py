"""Recording what visitors ask. No network."""
import json

import pytest
from fastapi.testclient import TestClient

import public
import questions
import server


@pytest.fixture
def site(monkeypatch, tmp_path):
    f = tmp_path / "q" / "questions.jsonl"
    monkeypatch.setattr(public, "QUESTIONS_FILE", f)
    monkeypatch.delenv("FEEDBACK_STORE", raising=False)
    monkeypatch.setattr(server, "answer_cache", public.AnswerCache())
    monkeypatch.setattr(server, "question_limiter", public.Limiter(100, 100, "x"))

    class Asker:
        def ask(self, q, conference, lens, fresh=False):
            yield {"type": "stage", "detail": "x"}
            if "boom" in q:
                raise RuntimeError("model down")
            yield {"type": "answer", "kind": "landscape", "covered": "kitchen" not in q, "routed_by": "rules", "latency_s": 2.0}
    monkeypatch.setattr(server, "get_asker", Asker)
    return TestClient(server.app), lambda: [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []


def test_each_question_is_recorded_once_without_who_asked(site):
    c, rows = site
    for _ in range(2):
        r = c.post("/api/ask", json={"q": " Retries? ", "conference": "sf-2026", "lens": "staff", "src": "typed"},
                   headers={"x-forwarded-for": "203.0.113.9"})
        assert '"type": "answer"' in r.text
    new, saved = rows()
    assert (new["q"], new["conference"], new["lens"], new["src"], new["covered"], new["from_cache"]) == \
        ("Retries?", "sf-2026", "staff", "typed", True, False)
    assert 0 <= new["latency_s"] < 1.5                # measured here, not the 2.0 the answer claims
    assert saved["from_cache"] and saved["latency_s"] is None
    assert "203.0.113.9" not in json.dumps(rows()) and not {"ip", "visitor"} & set(new)


def test_failures_and_odd_sources(site):
    c, rows = site
    assert '"type": "error"' in c.post("/api/ask", json={"q": "boom", "src": "<script>"}).text
    assert [(r["outcome"], r["src"]) for r in rows()] == [("error", "link")]


def test_evals_are_not_recorded_but_old_pages_are(site):
    c, rows = site
    c.get("/api/ask", params={"q": "a?", "fresh": 1})
    assert rows() == []
    c.get("/api/ask", params={"q": "a?"})
    assert len(rows()) == 1


def test_a_failed_or_capped_record_never_costs_the_answer(site, monkeypatch, capsys):
    c, rows = site
    monkeypatch.setattr(server, "question_limiter", public.Limiter(1, 10, "x"))
    assert all('"type": "answer"' in c.post("/api/ask", json={"q": f"q{i}"}).text for i in range(3))
    assert len(rows()) == 1
    monkeypatch.setattr(server, "question_limiter", public.Limiter(9, 10, "x"))
    monkeypatch.setenv("FEEDBACK_STORE", "firestore")

    def down():
        raise RuntimeError("secret question")
    monkeypatch.setattr(public, "_firestore", down)
    assert '"type": "answer"' in c.post("/api/ask", json={"q": "q9"}).text
    assert "[questions] not saved (RuntimeError)" in (out := capsys.readouterr().out) and "secret" not in out


def test_firestore_records_expire(monkeypatch):
    import datetime as dt
    got = []

    class FS:
        def collection(self, name):
            return type("C", (), {"add": lambda s, r, timeout: got.append((name, r))})()
    monkeypatch.setenv("FEEDBACK_STORE", "firestore")
    monkeypatch.setattr(public, "_firestore", FS)
    public.save_question({"q": "a?"})
    (name, r), = got
    assert name == "atlas_questions" and 89 <= (r["expire_at"] - dt.datetime.now(dt.timezone.utc)).days <= 90


def test_the_report():
    row = lambda q, **k: {"q": q, "at": "2026-12-26T10:00:00+00:00", "lens": "staff", "src": "typed", "kind": "landscape",
                          "covered": True, "outcome": "answer", "from_cache": False, "latency_s": 3.0, **k}
    text = questions.report([row("Retries?"), row("retries "), row("Kitchen?\x1b[2J", covered=False),
                             row("Ready?", src="starter", from_cache=True), row("Bad", kind=None, outcome="error")])
    assert "5 questions, 4 different" in text and "   2×  Retries?" in text
    gaps = text.split("NOT COVERED")[1].split("FAILED")[0]
    assert "Kitchen?" in gaps and "Retries" not in gaps and "\x1b" not in text
    assert "Ready?" not in text.split("MOST ASKED")[1]
    assert questions.report([]) == "No questions recorded yet."


def test_a_slow_answer_stops_with_a_kind_message_and_is_kept_for_next_time(site, monkeypatch):
    import time
    c, rows = site

    class Slow:
        def ask(self, q, conference, lens, fresh=False):
            yield {"type": "stage", "detail": "searching"}
            time.sleep(.6)
            yield {"type": "answer", "kind": "landscape", "covered": True, "routed_by": "rules"}
    monkeypatch.setattr(server, "get_asker", Slow)
    monkeypatch.setattr(server, "ANSWER_TIMEOUT_S", .2)
    t = time.perf_counter()
    r = c.post("/api/ask", json={"q": "slow?"}).text
    assert time.perf_counter() - t < .55
    assert "searching" in r and '"slow": true' in r and "try again" in r and '"type": "answer"' not in r
    assert rows()[0]["outcome"] == "timeout"
    time.sleep(.6)
    assert '"type": "answer"' in c.post("/api/ask", json={"q": "slow?"}).text
    assert rows()[1]["from_cache"]


def test_the_limit_is_on_the_whole_answer_not_each_step():
    import time

    def drip():
        for i in range(20):
            time.sleep(.05)
            yield i
    got = []
    with pytest.raises(public.TooSlow):
        for x in public.within(.3, drip()):
            got.append(x)
    assert 2 <= len(got) <= 6
    assert list(public.within(5, iter([1, 2]))) == [1, 2]


@pytest.mark.parametrize("problem", ["slow", "broken"])
def test_an_uncovered_answer_stands_when_the_check_fails(site, monkeypatch, problem):
    import time
    c, rows = site
    early = {"type": "answer", "kind": "landscape", "covered": False, "routed_by": "m"}

    class Asker:
        def ask(self, q, conference, lens, fresh=False):
            yield {"type": "partial", "part": "uncovered", "answer": early}
            if problem == "broken":
                raise RuntimeError("model down")
            time.sleep(.5)
    monkeypatch.setattr(server, "get_asker", Asker)
    monkeypatch.setattr(server, "ANSWER_TIMEOUT_S", .2)
    r = c.post("/api/ask", json={"q": "kitchen?"}).text.strip().split("\n\n")
    assert json.loads(r[-1][6:]) == early and "error" not in r[-1]
    assert [(x["outcome"], x["covered"]) for x in rows()] == [("answer", False)]
