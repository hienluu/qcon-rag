#!/usr/bin/env python3
"""Drive the ADK router agent in-process and report what it actually did.

Used by the eval harness (and available to the server). Deliberately not the
scaffolded FastAPI app: that module calls google.auth.default() at import, which
fails in an AI-Studio-only setup with no GCP credentials.

Beyond the answer text, this returns the session IDs the agent *saw through its
tools*. That is what makes the agent comparable to the `rag` and `full` modes on
retrieval metrics — recall is measured against what reached the model, however
it got there.
"""
from __future__ import annotations

import asyncio
import pathlib
import time

MAX_CALLS = 8        # model calls per question; most need 2 or 3, and ADK would allow 500

ROOT = pathlib.Path(__file__).parent


def _title_index() -> dict[str, list[dict]]:
    """title -> sessions with that title (a talk can repeat across conferences).

    aggregate_sessions reports group members by title (it is a human-readable
    summary, not a join key), so titles have to be mapped back to IDs to count
    them as retrieved.
    """
    import sessions as S
    out: dict[str, list[dict]] = {}
    for r in S.load():
        out.setdefault(r.get("title") or "", []).append(r)
    return out


def _context_from_result(name: str, args: dict, result) -> list[str]:
    """What the model actually had in front of it, verbatim from the tool.

    Reconstructing context from session records instead drops two things the
    agent genuinely used: the speaker-bio chunk text that search_sessions
    returns, and the computed totals that filter/aggregate return. Faithfulness
    then scores bio-derived answers and correct counts as unsupported, because
    the supporting evidence was never shown to the judge.
    """
    if not isinstance(result, dict) or result.get("error"):
        return []
    call = f"{name}({', '.join(f'{k}={v!r}' for k, v in (args or {}).items() if v not in ('', 0, None))})"
    out: list[str] = []

    if name == "search_sessions":
        for s in result.get("sessions") or []:
            out.append(s.get("text") or "")
        return [c for c in out if c]

    lines = [f"{call} returned:"]
    if (total := result.get("total")) is not None:
        lines.append(f"  total = {total}")
    for s in (result.get("sessions") or [])[:30] if not result.get("speakers") else []:
        who = "; ".join(s.get("speaker_titles") or s.get("speakers") or []) or "—"
        lines.append(f"  - {s.get('title')} | {who} | {s.get('date')} "
                     f"{s.get('start_time')} | {s.get('location')}")
        lines += [f"    bio of {n}: {b}" for n, b in (s.get("speaker_bios") or {}).items()]
        if s.get("abstract"):
            lines.append(f"    abstract: {s['abstract']}")
    for g in (result.get("groups") or [])[:30]:
        lines.append(f"  - {g.get('key')}: {g.get('count')}")
    for label in ("speakers", "title_mentions", "former"):       # find_company_speakers
        for p in result.get(label) or []:
            talks = "; ".join(f"{t['title']} ({t['conference']}, {t['date']} {t['start_time']}, "
                              f"{t['location']})" for t in p["sessions"])
            lines.append(f"  - {label}: {p['name']} — {p['title']} | {talks}")
    for c in result.get("companies") or []:                       # rank_companies
        lines.append(f"  - {c['company']}: {c['speakers']} speakers {', '.join(c.get('names') or [])}")
    if (u := result.get("ungrouped")):
        lines.append(f"  ({u} sessions have no value for that field)")
    return ["\n".join(lines)]


def _found(name: str, args: dict, result) -> bool:
    """An exact lookup matched something. Search always returns its nearest, and a word
    found somewhere ("space") doesn't mean the subject is covered: neither counts."""
    return (name != "search_sessions" and not args.get("text") and not args.get("topic") and isinstance(result, dict) and not result.get("error")
            and bool(result.get("total")) and result.get("groups") != [])


def _ids_from_result(result, titles: dict[str, list[dict]],
                     conference: str | None = None) -> list[str]:
    """Session IDs mentioned anywhere in a tool result. `conference` is the tool
    call's own filter: it decides which session a repeated title refers to."""
    from sitemaps import conferences
    try:
        conf = conferences.resolve(conference)
    except ValueError:              # the tool call itself failed the same way
        conf = None
    out: list[str] = []
    if not isinstance(result, dict):
        return out
    for s in result.get("sessions") or []:
        if isinstance(s, dict):
            sid = s.get("session_id") or s.get("id")
            if sid:
                out.append(sid)
    for g in result.get("groups") or []:
        for t in (g.get("sessions") or []) if isinstance(g, dict) else []:
            out += [r["id"] for r in titles.get(t, [])
                    if not conf or r["conference_id"] == conf]
    return out


class AgentRunner:
    """One agent, reused across questions; a fresh session per question."""

    def __init__(self, user_id: str = "eval") -> None:
        self.user_id = user_id
        self._runner = None
        self._app = None
        self._titles: dict[str, str] = {}

    def _ensure(self):
        if self._runner is None:
            from google.adk.runners import InMemoryRunner

            from app.agent import app as adk_app
            self._app = adk_app
            self._runner = InMemoryRunner(app=adk_app)
            self._titles = _title_index()
        return self._runner

    def load(self) -> None:
        """Everything the first question would otherwise wait for."""
        self._ensure()
        import llm
        if llm.provider() == "openai":
            import litellm  # noqa: F401 - ADK imports it only when a question runs; it is the slowest part

    async def ask_async(self, question: str, conference: str | None = None) -> dict:
        """`conference` scopes the question the way a conference picker in a UI
        would: the agent is told which event the user is browsing. Without it,
        the agent must work out the conference from the question itself."""
        runner = self._ensure()
        # Fresh session per question: eval questions are independent, and a
        # shared session would let one answer leak into the next.
        sess = await runner.session_service.create_session(
            app_name=self._app.name, user_id=self.user_id)
        try:
            return await self._run(runner, sess, question, conference)
        finally:                         # kept in memory otherwise, for as long as the server runs
            await self._forget(runner, sess)

    async def _forget(self, runner, sess) -> None:
        try:
            await runner.session_service.delete_session(
                app_name=self._app.name, user_id=self.user_id, session_id=sess.id)
        except Exception as e:           # noqa: BLE001 - tidying up must not lose the answer
            print(f"[agent] session not deleted ({type(e).__name__})", flush=True)

    async def _run(self, runner, sess, question: str, conference: str | None) -> dict:
        from google.genai import types

        t0 = time.perf_counter()
        tool_calls: list[dict] = []
        session_ids: list[str] = []
        contexts: list[str] = []
        pending_args: dict[str, dict] = {}
        found = False
        prompt_tokens = output_tokens = 0
        final = ""

        import llm
        from google.adk.agents.run_config import RunConfig
        text = f"<question>{llm.quoted(question)}</question>"      # see THE QUESTION in app/agent.py
        if conference:
            from sitemaps import conferences
            c = conferences.get(conference)
            text = (f"[The user is browsing {c['name']} {c['year']} "
                    f"(conference={conference}).]\n{text}")
        msg = types.Content(role="user", parts=[types.Part(text=text)])
        async for ev in runner.run_async(user_id=self.user_id, session_id=sess.id,
                                         new_message=msg,
                                         run_config=RunConfig(max_llm_calls=MAX_CALLS)):
            for part in (ev.content.parts if ev.content and ev.content.parts else []):
                if fc := getattr(part, "function_call", None):
                    tool_calls.append({"name": fc.name, "args": dict(fc.args or {})})
                    pending_args[fc.id or fc.name] = dict(fc.args or {})
                if fr := getattr(part, "function_response", None):
                    resp = fr.response if isinstance(fr.response, dict) else {}
                    inner = resp.get("result", resp)
                    args = pending_args.pop(fr.id or fr.name, {})
                    session_ids += _ids_from_result(inner, self._titles,
                                                    args.get("conference"))
                    contexts += _context_from_result(fr.name, args, inner)
                    found |= _found(fr.name, args, inner)
            if u := getattr(ev, "usage_metadata", None):
                prompt_tokens += getattr(u, "prompt_token_count", 0) or 0
                output_tokens += getattr(u, "candidates_token_count", 0) or 0
            if ev.is_final_response() and ev.content and ev.content.parts:
                # reasoning models return their thinking as parts marked
                # `thought`, beside the answer; it must never reach the reader
                final = "".join(p.text or "" for p in ev.content.parts if not p.thought)

        return {
            "text": final.strip(),
            "session_ids": list(dict.fromkeys(session_ids)),   # order-preserving dedup
            "contexts": list(dict.fromkeys(contexts)),
            "tool_calls": tool_calls,
            "n_tool_calls": len(tool_calls),
            "exact_match": found,
            "prompt_tokens": prompt_tokens,
            "output_tokens": output_tokens,
            "latency_s": time.perf_counter() - t0,
        }

    def ask(self, question: str, conference: str | None = None) -> dict:
        return asyncio.run(self.ask_async(question, conference))


if __name__ == "__main__":
    import sys
    r = AgentRunner()
    q = " ".join(sys.argv[1:]) or "How many talks are on June 1?"
    out = r.ask(q)
    print(f"Q: {q}")
    for c in out["tool_calls"]:
        args = {k: v for k, v in c["args"].items() if v not in ("", 0, None)}
        print(f"   → {c['name']}({args})")
    print(f"   sessions seen: {len(out['session_ids'])}")
    print(f"   {out['latency_s']:.1f}s · {out['prompt_tokens']}+{out['output_tokens']} tok")
    print(f"\n{out['text'][:500]}")
