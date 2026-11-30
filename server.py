#!/usr/bin/env python3
"""FastAPI server for the QCon RAG Explorer.

  uv run uvicorn server:app --reload    # or: .venv/bin/python server.py
"""
from __future__ import annotations

import pathlib

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import tracing

ROOT = pathlib.Path(__file__).parent
STATIC = ROOT / "static"

# Load .env before anything reads LANGSMITH_* — tracing.enable() needs the key
# present, and it must be the thing that decides, not a stale env var.
load_dotenv(ROOT / ".env")
tracing.sync_env()          # neutralize any LANGSMITH_TRACING from .env until enable() runs

from engine import RagEngine  # noqa: E402  — must follow sync_env()

app = FastAPI(title="QCon RAG Explorer",
              description="A glass-box RAG pipeline over the QCon AI Boston 2026 program")
engine: RagEngine | None = None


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


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=False)
