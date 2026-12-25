"""Lookup or topic? A small decision model chooses, with the rules in ask.py behind it.

Configuration (.env):

  DECISION_MODEL=momento/elephant-1     unset: the rules decide, as before
  DECISION_MODEL_BASE_URL=...           default: LLM_BASE_URL
  DECISION_TIMEOUT_MS=600               default: 600; after this the rules decide
  DECISION_MODEL_API_KEY=...            default: LLM_API_KEY, if both are on the same host

The model is called at /decisions, not /chat/completions: it takes a text and a
typed question and returns a probability per choice. If it fails or is slow the
rules answer, so routing never breaks a question. eval_router.py compares them."""
from __future__ import annotations

import os
import pathlib
import threading
import time

import httpx
from dotenv import load_dotenv

import public
import tracing

load_dotenv(pathlib.Path(__file__).parent / ".env")
tracing.sync_env()          # .env must not switch tracing on; see tracing.py

TIMEOUT_MS = 600            # default; a running model answers in about 140 ms
INSTRUCTIONS = ("The text was typed into a search box over the programs of four software engineering conferences. "
                "Which system should answer it?")
CRITERIA = {
    "lookup": "The conference database: who is speaking, which companies or job titles the speakers have, a named "
              "person, how many talks or speakers, dates, times, rooms, tracks, keynotes, panels, workshops, "
              "repeated talks, or which talks mention a word",
    "topic": "The content of the talks: how or why engineering teams do something, what a company learned or how it "
             "builds things, advice, comparisons, opinions, or the bare name of a technology or practice"}

_client: httpx.Client | None = None
_lock = threading.Lock()


def model() -> str:
    return (os.environ.get("DECISION_MODEL") or "").strip()


def timeout_s() -> float:
    raw = (os.environ.get("DECISION_TIMEOUT_MS") or "").strip()
    try:
        ms = float(raw or TIMEOUT_MS)
        if not 0 < ms < float("inf"):
            raise ValueError
    except ValueError:
        print(f"[router] DECISION_TIMEOUT_MS={raw!r} is not a positive number; using {TIMEOUT_MS}", flush=True)
        ms = TIMEOUT_MS
    return ms / 1000


def _http() -> httpx.Client:
    global _client
    with _lock:
        if _client is None:             # one client: a kept-open connection saves the handshake
            _client = httpx.Client()
    return _client


def decide(question: str, name: str | None = None, timeout: float | None = None) -> dict:
    """The model's answer as returned: choice, confidence, probabilities. Raises if it can't say."""
    llm_url = os.environ.get("LLM_BASE_URL") or ""
    base = os.environ.get("DECISION_MODEL_BASE_URL") or llm_url
    key = os.environ.get("DECISION_MODEL_API_KEY")
    if not key and httpx.URL(base).host == httpx.URL(llm_url).host:      # never send one host's key to another
        key = os.environ.get("LLM_API_KEY")
    if not base or not key:
        raise RuntimeError("DECISION_MODEL needs a base URL and a key (DECISION_MODEL_* or LLM_*)")
    r = _http().post(base.rstrip("/") + "/decisions", timeout=timeout or timeout_s(),
                     headers={"Authorization": f"Bearer {key}"},
                     json={"model": name or model(), "state": question, "questions": {
                         "route": {"type": "choice", "instructions": INSTRUCTIONS, "criteria": CRITERIA}}})
    r.raise_for_status()
    answer = r.json()["answers"]["route"]
    float(answer["probabilities"]["lookup"])        # an answer without this is no answer
    return answer


def p_lookup(question: str, name: str | None = None, timeout: float | None = None) -> float:
    return float(decide(question, name, timeout)["probabilities"]["lookup"])


def route(question: str) -> tuple[str, str]:
    """("lookup" or "landscape", who decided: a model name or "rules")"""
    import ask
    if model():
        t0 = time.perf_counter()
        try:
            a = decide(question)
            p = float(a["probabilities"]["lookup"])
            # the deployed site's logs don't keep what visitors typed
            asked = "" if public.PUBLIC else f" | {question}"
            print(f"[router] {'lookup' if p >= 0.5 else 'topic'} | probabilities {a['probabilities']} | "
                  f"confidence {a.get('confidence')} | latency {(time.perf_counter() - t0) * 1000:.0f} ms | "
                  f"{model()}{asked}", flush=True)
            return ("lookup" if p >= 0.5 else "landscape"), model()
        except Exception as e:           # noqa: BLE001 - any failure: the rules still work
            print(f"[router] {model()} failed after {time.perf_counter() - t0:.2f}s ({type(e).__name__}: {e}); "
                  "using the rules", flush=True)
    return ask.route(question), "rules"


def warm() -> None:
    """Open the connection and wake the model, so the first visitor doesn't."""
    if model():
        p_lookup("hello", timeout=20)
