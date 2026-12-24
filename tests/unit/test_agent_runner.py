"""AgentRunner against a fake ADK runner: no network, no key."""
from __future__ import annotations

import pathlib
import sys
from types import SimpleNamespace

from google.adk.events import Event
from google.genai import types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from agent_runner import AgentRunner  # noqa: E402


def _ask(*parts: types.Part) -> str:
    class FakeSessions:
        async def create_session(self, **_):
            return SimpleNamespace(id="s1")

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
