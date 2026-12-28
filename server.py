#!/usr/bin/env python3
"""FastAPI server: the Program Atlas (/) and the RAG Explorer (/explorer).

  uv run uvicorn server:app --reload    # or: .venv/bin/python server.py
"""
from __future__ import annotations

import json
import time
import threading
import os
import pathlib

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import tracing

ROOT = pathlib.Path(__file__).parent
STATIC = ROOT / "static"
INSIGHTS = ROOT / "insights"

# Load .env before anything reads LANGSMITH_* — tracing.enable() needs the key
# present, and it must be the thing that decides, not a stale env var.
load_dotenv(ROOT / ".env")
tracing.sync_env()          # neutralize any LANGSMITH_TRACING from .env until enable() runs

import llm  # noqa: E402
from engine import RagEngine  # noqa: E402  — must follow sync_env()
from public import (ANSWER_TIMEOUT_S, PUBLIC, TooSlow, within, client_ip, ask_limiter, feedback_limiter,  # noqa: E402
                    suggest_limiter, question_limiter, answer_cache,
                    question_record, save_feedback, save_question)

app = FastAPI(title="QCon RAG Explorer",
              description="A glass-box RAG pipeline over the QCon AI Boston 2026 program")
engine: RagEngine | None = None
asker = None
_asker_lock = threading.Lock()


def get_engine() -> RagEngine:
    global engine
    if engine is None:
        engine = RagEngine()
    return engine


@app.on_event("startup")
def _warm() -> None:
    # Tracing is switched on HERE and nowhere else — this is the interactive
    # path. CLI scripts and eval_ragas.py never call tracing.enable(), so batch
    # runs stay out of LangSmith.
    if tracing.enable():
        print(f"[tracing] LangSmith enabled -> project '{tracing.project()}'")
    else:
        print(f"[tracing] LangSmith DISABLED: {tracing.reason()}")
    get_engine()          # build indexes once, not on first request
    import starters
    answer_cache.prepared = {answer_cache.key(q, None, lens): a for q, lens, a in starters.load()}
    print(f"[starters] {len(answer_cache.prepared)} prepared answers")
    if PUBLIC:
        # Cloud Run slows the processor between requests, so background work
        # stalls there: finish before accepting visitors.
        _warm_lookup()
        _warm_search()
    else:
        # In the background: it takes seconds, and the front page doesn't need it.
        threading.Thread(target=lambda: (_warm_lookup(), _warm_search()), daemon=True).start()


def _warm_lookup() -> None:
    t0 = time.perf_counter()
    try:
        get_asker().warm_lookup()
        import router
        router.warm()
        print(f"[warm] lookup agent ready in {time.perf_counter() - t0:.1f}s", flush=True)
    except Exception as e:           # noqa: BLE001 - the first lookup tries again and reports it
        print(f"[warm] lookup agent not loaded ({type(e).__name__}: {e})", flush=True)


def _warm_search() -> None:
    """One search, so the first topic question doesn't wait for connections and indexes (~3 s on Cloud Run)."""
    t0 = time.perf_counter()
    try:
        get_asker().warm_search()
        print(f"[warm] search ready in {time.perf_counter() - t0:.1f}s", flush=True)
    except Exception as e:           # noqa: BLE001 - the first question tries again and reports it
        print(f"[warm] search not warmed ({type(e).__name__}: {e})", flush=True)


class RetrieveIn(BaseModel):
    query: str = Field(min_length=1)
    k: int = Field(8, ge=1, le=20)
    pool: int = Field(30, ge=5, le=100)
    rrf_k: int = Field(60, ge=1, le=200)
    mode: str = Field("hybrid", pattern="^(hybrid|dense|bm25)$")
    date: str | None = None
    kind: str | None = None
    conference: str | None = None     # conference_id; None = all conferences
    thread_id: str | None = None      # groups a browser session's runs


class AnswerIn(BaseModel):
    query: str = Field(min_length=1)
    session_ids: list[str] = []
    full_context: bool = False
    thread_id: str | None = None


def _ls_extra(body) -> dict:
    """LangSmith metadata: thread_id groups a browser session's runs together."""
    meta = {"thread_id": body.thread_id or "anonymous", "source": "ui"}
    return {"langsmith_extra": {"metadata": meta}} if tracing.enabled() else {}


def _not_public() -> None:
    # The glass-box explorer (raw scores, tracing state, direct LLM calls) is a
    # local tool; a public deployment serves only the Atlas.
    if PUBLIC:
        raise HTTPException(status_code=404, detail="not found")


@app.get("/api/stats")
def stats() -> dict:
    _not_public()
    return {**get_engine().stats(),
            "tracing": {"enabled": tracing.enabled(), "project": tracing.project(),
                        "reason": tracing.reason()}}


@app.post("/api/retrieve")
def retrieve(body: RetrieveIn) -> dict:
    _not_public()
    try:
        return get_engine().retrieve(
            body.query, k=body.k, pool=body.pool, rrf_k=body.rrf_k,
            mode=body.mode, date=body.date, kind=body.kind,
            conference=body.conference, **_ls_extra(body))
    except Exception as e:                       # surface real cause to the UI
        raise HTTPException(status_code=500, detail=f"{type(e).__name__}: {e}")


@app.post("/api/answer")
def answer(body: AnswerIn) -> dict:
    _not_public()
    if not body.session_ids and not body.full_context:
        raise HTTPException(status_code=400, detail="no sessions to answer from")
    try:
        return get_engine().answer(body.query, body.session_ids, body.full_context,
                                   **_ls_extra(body))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"{type(e).__name__}: {e}")


@app.get("/api/session/{session_id:path}")
def session(session_id: str) -> dict:
    rec = get_engine().sessions.get(session_id)
    if not rec:
        raise HTTPException(status_code=404, detail="unknown session")
    return rec


# ------------------------------------------------------------------ atlas
def _session_card(r: dict, meta: dict) -> dict:
    """What the atlas needs about one talk: enough to list it and open it."""
    return {
        "id": r["id"], "title": r["title"], "url": r["url"], "kind": r["kind"],
        "conference_id": r["conference_id"],
        "date": r.get("date"), "day_of_week": r.get("day_of_week"),
        "start_time": r.get("start_time"), "timezone": r.get("timezone"),
        "duration_minutes": r.get("duration_minutes"), "location": r.get("location"),
        "track": r.get("track"), "topics": r.get("topics") or [],
        "abstract_paragraphs": r.get("abstract_paragraphs")
                               or ([r["abstract"]] if r.get("abstract") else []),
        "speakers": [{"name": s.get("name"), "tagline": s.get("tagline"),
                      "photo_url": s.get("photo_url")}
                     for s in r["speakers"] if s.get("name")],
        "companies": meta.get("companies", []), "theme": meta.get("theme"),
    }


@app.get("/api/insights")
def insights() -> dict:
    """Themes, areas and companies from build_insights.py, plus every session
    the themes refer to. Read per request so a rebuild shows up on reload."""
    path = INSIGHTS / "insights.json"
    if not path.exists():
        raise HTTPException(status_code=404,
                            detail="no insights yet; run build_insights.py")
    data = json.loads(path.read_text())
    from sitemaps import conferences
    recs = conferences.load_all()
    data["session_index"] = {r["id"]: _session_card(r, data["sessions"].get(r["id"], {}))
                             for r in recs}
    # A theme's "[n]" citations number its talks in the order build_insights.py
    # showed them to the model: load order, filtered to the theme (not the
    # "most typical first" order of theme["sessions"]). Verified 2026-12-09
    # against the cached labels of all 19 themes with approaches.
    for th in data["themes"]:
        members = set(th["sessions"])
        th["cite_order"] = [r["id"] for r in recs if r["id"] in members]
    data["conference_meta"] = {cid: {"name": c["name"], "year": c["year"]}
                               for cid, c in conferences.CONFERENCES.items()}
    ov = INSIGHTS / "overrides.json"
    data["overrides"] = json.loads(ov.read_text()) if ov.exists() else {}
    import starters
    data["starters"] = starters.groups()
    data["public"] = PUBLIC          # the page hides local-only links when deployed
    return data


def get_asker():
    global asker
    with _asker_lock:                # the startup thread and a first question may both get here
        if asker is None:
            from ask import Asker
            asker = Asker(get_engine())
    return asker


class AskIn(BaseModel):
    q: str = Field(max_length=2000)
    conference: str | None = Field(None, max_length=40)
    lens: str = Field("architect", max_length=20)
    src: str = Field("", max_length=20)           # how the question was asked: public.QUESTION_SOURCES


@app.post("/api/ask")
def ask(body: AskIn, request: Request) -> StreamingResponse:
    """What the page uses. POST, so questions stay out of the request logs, which
    keep the web address next to the visitor's IP address."""
    return _ask(request, body.q, body.conference, body.lens, body.src)


@app.get("/api/ask")
def ask_get(request: Request, q: str, conference: str | None = None,
            lens: str = "architect", fresh: bool = False) -> StreamingResponse:
    """The same, for the evals and for pages opened before a deploy. `fresh`
    skips saved answers and the question record; ignored when public."""
    return _ask(request, q, conference, lens, "", fresh and not PUBLIC)


def _ask(request: Request, q: str, conference: str | None, lens: str, src: str,
         fresh: bool = False) -> StreamingResponse:
    """Server-sent events: progress stages, then one answer (or an error).
    Errors and limits are sent as events, not HTTP codes."""
    q = llm.one_line(q)[:500]
    if not q:
        raise HTTPException(status_code=400, detail="empty question")
    if conference:
        from sitemaps import conferences
        try:
            conference = conferences.resolve(conference)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    sse = lambda ev: f"data: {json.dumps(ev, ensure_ascii=False)}\n\n"
    key, t0 = answer_cache.key(q, conference, lens), time.perf_counter()

    def last(ev: dict, from_cache: bool = False):
        """Send the final event and record the question. The record is started first, since the
        page may hang up once it has the answer, and waited for after: Cloud Run slows the
        processor when no request is open."""
        t = None
        if not fresh and question_limiter.check(client_ip(request)) is None:
            t = threading.Thread(target=save_question, daemon=True,
                                 args=(question_record(q, conference, lens, src, ev, from_cache,
                                                       time.perf_counter() - t0),))
            t.start()
        yield sse(ev)
        if t:
            t.join(timeout=5)

    def answer():
        for ev in get_asker().ask(q, conference or None, lens, fresh=fresh):
            if ev.get("type") == "answer":
                answer_cache.put(key, ev)         # here, so that a late answer is kept for the next try
            yield ev

    def stream():
        hit = None if fresh else answer_cache.get(key)
        if hit:                                   # same question already answered: free
            yield from last(hit, from_cache=True)
            return
        refused = ask_limiter.check(client_ip(request))
        if refused:
            yield sse({"type": "error", "limit": True, "detail": refused})
            return
        shown = None                              # a "not covered" answer, while the facts are checked
        try:
            for ev in within(ANSWER_TIMEOUT_S, answer()):
                if ev.get("type") == "answer":
                    yield from last(ev)
                else:
                    if ev.get("part") == "uncovered":
                        shown = ev["answer"]
                    yield sse(ev)
        except TooSlow:
            print(f"[ask] no answer after {ANSWER_TIMEOUT_S}s", flush=True)
            yield from last(shown or {"type": "error", "slow": True,
                             "detail": "This is taking longer than usual. Please try again in a minute."})
        except Exception as e:
            print(f"[ask] {type(e).__name__}: {e}", flush=True)
            detail = ("The model call failed. Please try again in a minute." if PUBLIC
                      else f"{type(e).__name__}: {e}")      # locally, show the real cause
            yield from last(shown or {"type": "error", "detail": detail})

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


class SuggestIn(BaseModel):
    text: str = Field(max_length=300)
    lens: str = Field("architect", max_length=20)
    conference: str | None = Field(None, max_length=40)


@app.post("/api/suggest")
def suggest_questions(body: SuggestIn, request: Request) -> dict:
    """Questions to ask, from what the visitor says is on their mind. POST, so the
    text stays out of request logs; never print it (see suggest.py)."""
    if len(body.text.strip()) < 2:
        raise HTTPException(status_code=400, detail="empty text")
    conference = None
    if body.conference:
        from sitemaps import conferences
        try:
            conference = conferences.resolve(body.conference)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    refused = suggest_limiter.check(client_ip(request))
    if refused:
        raise HTTPException(status_code=429, detail=refused)
    from suggest import suggest
    try:
        return suggest(get_engine(), body.text, body.lens, conference)
    except Exception as e:           # noqa: BLE001 - the message could quote the text: name the type only
        print(f"[suggest] {type(e).__name__}", flush=True)
        raise HTTPException(status_code=502, detail="Couldn't write suggestions just now. Please try again in a minute.")


def _local_only(request: Request) -> None:
    # Review edits write a file in the repo: never from anywhere but this machine.
    if request.client is None or request.client.host not in ("127.0.0.1", "::1", "localhost"):
        raise HTTPException(status_code=403, detail="review edits are local-only")


@app.post("/api/overrides")
def save_overrides(body: dict, request: Request) -> dict:
    """Theme review edits -> insights/overrides.json. Names apply on the next
    page load; moves need `build_insights.py` (the moved themes are relabelled)."""
    _local_only(request)
    clean = {
        "themes": {str(k): {f: str(v[f]) for f in ("name", "tagline", "short", "anchor") if v.get(f)}
                   for k, v in (body.get("themes") or {}).items() if isinstance(v, dict)},
        "areas": {str(k): str(v) for k, v in (body.get("areas") or {}).items() if v},
        "moves": {str(k): int(v) for k, v in (body.get("moves") or {}).items()},
    }
    (INSIGHTS / "overrides.json").write_text(json.dumps(clean, indent=1, ensure_ascii=False) + "\n")
    return {"status": "saved", **{k: len(v) for k, v in clean.items()}}


class FeedbackIn(BaseModel):
    kind: str = Field(pattern="^(answer|general)$")
    rating: str | None = Field(None, pattern="^(up|down)$")
    comment: str = Field("", max_length=2000)
    contact: str = Field("", max_length=200)
    q: str = Field("", max_length=500)
    conference: str | None = Field(None, max_length=40)
    lens: str | None = Field(None, max_length=20)
    page: str = Field("", max_length=300)
    id: str = Field(pattern=r"^[a-z0-9]{6,40}$")
    visitor: str = Field("", max_length=40)


@app.post("/api/feedback")
def feedback(body: FeedbackIn, request: Request) -> dict:
    """A tester's rating or comment. For an answer, the server attaches what it
    actually returned (from the answer cache), not what the page claims."""
    if body.kind == "general" and not body.comment.strip():
        raise HTTPException(status_code=400, detail="empty feedback")
    if body.kind == "answer" and not (body.rating or body.comment.strip()):
        raise HTTPException(status_code=400, detail="empty feedback")
    refused = feedback_limiter.check(client_ip(request))
    if refused:
        raise HTTPException(status_code=429, detail=refused)
    rec = body.model_dump()
    if body.kind == "answer":
        a = answer_cache.get(answer_cache.key(body.q.strip(), body.conference, body.lens or ""))
        if a:
            rec["answer"] = {"takeaway": a.get("takeaway") or a.get("headline"),
                             "approaches": [x.get("name") for x in a.get("approaches", [])],
                             "covered": a.get("covered"), "latency_s": a.get("latency_s"),
                             "route": a.get("kind"), "routed_by": a.get("routed_by")}
    save_feedback(rec)
    return {"status": "saved"}


@app.get("/")
def atlas() -> FileResponse:
    # browsers must check for a newer page, or a deploy can go unseen for a while
    return FileResponse(STATIC / "atlas.html", headers={"Cache-Control": "no-cache"})


@app.get("/explorer")
def explorer() -> FileResponse:
    _not_public()
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=int(os.environ.get("PORT", 8000)), reload=False)
