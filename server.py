#!/usr/bin/env python3
"""FastAPI server: the Program Atlas (/) and the RAG Explorer (/explorer).

  uv run uvicorn server:app --reload    # or: .venv/bin/python server.py
"""
from __future__ import annotations

import json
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

from engine import RagEngine  # noqa: E402  — must follow sync_env()

app = FastAPI(title="QCon RAG Explorer",
              description="A glass-box RAG pipeline over the QCon AI Boston 2026 program")
engine: RagEngine | None = None
asker = None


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


@app.get("/api/stats")
def stats() -> dict:
    return {**get_engine().stats(),
            "tracing": {"enabled": tracing.enabled(), "project": tracing.project(),
                        "reason": tracing.reason()}}


@app.post("/api/retrieve")
def retrieve(body: RetrieveIn) -> dict:
    try:
        return get_engine().retrieve(
            body.query, k=body.k, pool=body.pool, rrf_k=body.rrf_k,
            mode=body.mode, date=body.date, kind=body.kind,
            conference=body.conference, **_ls_extra(body))
    except Exception as e:                       # surface real cause to the UI
        raise HTTPException(status_code=500, detail=f"{type(e).__name__}: {e}")


@app.post("/api/answer")
def answer(body: AnswerIn) -> dict:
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
    data["session_index"] = {r["id"]: _session_card(r, data["sessions"].get(r["id"], {}))
                             for r in conferences.load_all()}
    data["conference_meta"] = {cid: {"name": c["name"], "year": c["year"]}
                               for cid, c in conferences.CONFERENCES.items()}
    ov = INSIGHTS / "overrides.json"
    data["overrides"] = json.loads(ov.read_text()) if ov.exists() else {}
    return data


def get_asker():
    global asker
    if asker is None:
        from ask import Asker
        asker = Asker(get_engine())
    return asker


@app.get("/api/ask")
def ask(q: str, conference: str | None = None, lens: str = "architect") -> StreamingResponse:
    """Server-sent events: progress stages, then one answer (or an error).
    GET so the browser's EventSource can consume it directly."""
    q = q.strip()[:500]
    if not q:
        raise HTTPException(status_code=400, detail="empty question")
    if conference:
        from sitemaps import conferences
        try:
            conference = conferences.resolve(conference)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    def stream():
        try:
            for ev in get_asker().ask(q, conference or None, lens):
                yield f"data: {json.dumps(ev, ensure_ascii=False)}\n\n"
        except Exception as e:                    # surface the real cause to the page
            yield f"data: {json.dumps({'type': 'error', 'detail': f'{type(e).__name__}: {e}'})}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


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
        "themes": {str(k): {f: str(v[f]) for f in ("name", "tagline", "anchor") if v.get(f)}
                   for k, v in (body.get("themes") or {}).items() if isinstance(v, dict)},
        "areas": {str(k): str(v) for k, v in (body.get("areas") or {}).items() if v},
        "moves": {str(k): int(v) for k, v in (body.get("moves") or {}).items()},
    }
    (INSIGHTS / "overrides.json").write_text(json.dumps(clean, indent=1, ensure_ascii=False) + "\n")
    return {"status": "saved", **{k: len(v) for k, v in clean.items()}}


@app.get("/")
def atlas() -> FileResponse:
    return FileResponse(STATIC / "atlas.html")


@app.get("/explorer")
def explorer() -> FileResponse:
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=False)
