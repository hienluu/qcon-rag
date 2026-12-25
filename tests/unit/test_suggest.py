"""Questions written from what a visitor says is on their mind. No network."""

import pytest

import llm
import public
import server
import sessions as S
import suggest

SECRET = "our secret Project Bluebird"


class Engine:
    sessions = {r["id"]: r for r in S.load()}

    def retrieve(self, text, **kw):
        self.text, self.kw = text, kw
        return {"selected": [{"session_id": i} for i in list(self.sessions)[:15]]}


@pytest.fixture
def says(monkeypatch):
    def reply(fit, *questions):
        seen = {}
        monkeypatch.setattr(llm, "generate", lambda prompt, **kw: (seen.update(prompt=prompt), type("R", (), {
            "json": lambda self: {"fit": fit, "questions": [{"question": q, "talks": t} for q, t in questions]}})())[1])
        return seen
    return reply


def test_only_questions_backed_by_two_real_talks(says):
    seen = says("good", ("A?", [1, 2]), ("B?", [3]), ("C?", [4, 99]), ("a?", [1, 2]), ("D?", [5, 6]))
    e = Engine()
    out = suggest.suggest(e, "  agent\n memory ", "director", "sf-2026")
    assert out == {"fit": "good", "questions": ["A?", "D?"]}
    assert e.text == "agent memory" and e.kw["conference"] == "sf-2026"
    assert "<<agent memory>>" in seen["prompt"] and "ORG view" in seen["prompt"]


def test_a_weak_match_gets_no_questions(says):
    says("partial", ("A?", [1, 2]), ("B?", [1, 2]))
    assert suggest.suggest(Engine(), "ios accessibility") == {"fit": "partial", "questions": []}
    says("good", ("A?", [1, 2]))                       # one question is not enough to stand on
    assert suggest.suggest(Engine(), "x y") == {"fit": "partial", "questions": []}


def test_what_people_type_is_not_printed_even_on_failure(monkeypatch, capsys):
    from fastapi.testclient import TestClient

    def boom(*a, **k):
        raise RuntimeError(SECRET)
    monkeypatch.setattr(server, "get_engine", Engine)
    monkeypatch.setattr(llm, "generate", boom)
    r = TestClient(server.app).post("/api/suggest", json={"text": SECRET})
    assert r.status_code == 502 and "Bluebird" not in r.text
    out = capsys.readouterr()
    assert "[suggest] RuntimeError" in out.out and "Bluebird" not in out.out + out.err


def test_it_is_not_traced(monkeypatch, says):
    from langsmith import utils
    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    utils.get_env_var.cache_clear()
    on = []
    e = Engine()
    real = e.retrieve
    e.retrieve = lambda *a, **k: (on.append(bool(utils.tracing_is_enabled())), real(*a, **k))[1]
    says("none")
    assert utils.tracing_is_enabled()
    suggest.suggest(e, "x y")
    utils.get_env_var.cache_clear()
    assert on == [False]


def test_its_limit_is_separate_from_answers(monkeypatch, says):
    from fastapi.testclient import TestClient
    says("none")
    monkeypatch.setattr(server, "get_engine", Engine)
    monkeypatch.setattr(server, "suggest_limiter", public.Limiter(1, 10, "suggestion requests"))
    before, c = server.ask_limiter.day_count, TestClient(server.app)
    assert c.post("/api/suggest", json={"text": "agents"}).status_code == 200
    r = c.post("/api/suggest", json={"text": "agents"})
    assert r.status_code == 429 and "suggestion requests" in r.json()["detail"]
    assert server.ask_limiter.day_count == before
    assert c.post("/api/suggest", json={"text": " "}).status_code == 400
