"""AgentRunner against a fake ADK runner: no network, no key."""
from __future__ import annotations

import pathlib
import sys
from types import SimpleNamespace

import pytest
from google.adk.events import Event
from google.genai import types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from agent_runner import AgentRunner  # noqa: E402


def _ask(*parts: types.Part) -> str:
    class FakeSessions:
        async def create_session(self, **_):
            return SimpleNamespace(id="s1")

        async def delete_session(self, **_):
            pass

    class FakeRunner:
        session_service = FakeSessions()

        async def run_async(self, **_):
            yield Event(author="root_agent",
                        content=types.Content(role="model", parts=list(parts)))

    r = AgentRunner()
    r._runner, r._app = FakeRunner(), SimpleNamespace(name="app")
    return r.ask("How many talks?")["text"]


def test_reasoning_is_not_part_of_the_answer():
    assert _ask(types.Part(text="Total is 41. Could note kinds.", thought=True),
                types.Part(text="QCon AI New York has "),
                types.Part(text="41 sessions.")) == "QCon AI New York has 41 sessions."


def test_plain_answer_is_unchanged():
    assert _ask(types.Part(text="41 sessions.")) == "41 sessions."


def _real_sessions(run_async):
    """An AgentRunner on ADK's own in-memory session store."""
    from google.adk.sessions.in_memory_session_service import InMemorySessionService
    store = InMemorySessionService()
    r = AgentRunner()
    r._runner, r._app = SimpleNamespace(session_service=store, run_async=run_async), SimpleNamespace(name="app")
    return r, lambda: sum(len(s) for users in store.sessions.values() for s in users.values())


async def _answer(**_):
    yield Event(author="root_agent", content=types.Content(role="model", parts=[types.Part(text="41")]))


async def _boom(**_):
    raise RuntimeError("model down")
    yield


def test_conversations_are_deleted_after_each_question():
    r, kept = _real_sessions(_answer)
    assert [r.ask(q)["text"] for q in ("a?", "b?", "c?")] == ["41"] * 3
    assert kept() == 0


def test_a_failed_question_leaves_nothing_behind():
    r, kept = _real_sessions(_boom)
    with pytest.raises(RuntimeError, match="model down"):
        r.ask("a?")
    assert kept() == 0


def test_failing_to_delete_does_not_lose_the_answer():
    r, _ = _real_sessions(_answer)

    async def broken(**_):
        raise OSError
    r._runner.session_service.delete_session = broken
    assert r.ask("a?")["text"] == "41"


def test_saved_answers_are_limited(monkeypatch):
    import ask
    import router
    monkeypatch.setattr(ask, "CACHE_SIZE", 3)
    monkeypatch.setattr(router, "route", lambda q: ("landscape", "rules"))
    a, calls = ask.Asker(engine=None), []
    a._landscape = lambda q, c, lens: (calls.append(q), iter([{"type": "answer", "covered": True, "q": q}]))[1]
    for q in ("1", "2", "3", "4", "4", "1"):
        assert list(a.ask(q))[-1]["q"] == q
    assert calls == ["1", "2", "3", "4", "1"] and len(a._cache) == 3      # "4" replayed; "1" had been dropped
