#!/usr/bin/env python3
"""LangSmith tracing — enabled ONLY for the interactive UI path.

Design constraints:

* Tracing must never turn on for eval runs or CLI scripts. Those are batch jobs;
  shipping hundreds of judge calls to LangSmith pollutes the project and slows
  the run. So nothing here reads LANGSMITH_TRACING from .env — `enable()` is
  called explicitly by server.py at startup and by nobody else.
* The core pipeline must not require langsmith. If the package is missing (core
  install without the `ui` extra), `traced` degrades to a no-op decorator.
* No API key means no tracing, silently. A missing key is a config choice, not
  an error, and must never break a query.
"""
from __future__ import annotations

import os

try:
    from langsmith import get_current_run_tree
    from langsmith import traceable as _traceable
    HAVE_LANGSMITH = True
except ImportError:                                   # pragma: no cover
    HAVE_LANGSMITH = False

DEFAULT_PROJECT = "qcon-rag-ui"
_enabled = False
_reason: str | None = None


def _verify_key(timeout: float = 6.0) -> tuple[bool, str]:
    """Cheap authenticated probe.

    Without this, an invalid key still turns tracing 'on' and every single
    request then fails its background ingest with a 403 — hundreds of lines of
    log noise for a problem that is knowable once, at startup.
    """
    import urllib.error
    import urllib.request
    endpoint = os.environ.get("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com").rstrip("/")
    req = urllib.request.Request(f"{endpoint}/api/v1/sessions?limit=1")
    req.add_header("x-api-key", os.environ["LANGSMITH_API_KEY"])
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return (200 <= r.status < 300), f"HTTP {r.status}"
    except urllib.error.HTTPError as e:
        hint = {401: "key not recognized", 403: "key rejected (revoked, or wrong org/region)"}
        return False, f"HTTP {e.code} — {hint.get(e.code, 'auth failed')} at {endpoint}"
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def enable(project: str = DEFAULT_PROJECT, verify: bool = True) -> bool:
    """Turn tracing on for this process. Returns whether it actually engaged.

    This function OWNS the LANGSMITH_TRACING variable. The SDK reads that var
    directly at call time, so a `LANGSMITH_TRACING=true` sitting in .env would
    otherwise switch tracing on behind our back — in batch jobs too, and with
    an unverified key. Force it off first; only a verified key turns it back on.
    """
    global _enabled, _reason
    os.environ["LANGSMITH_TRACING"] = "false"
    if not HAVE_LANGSMITH:
        _reason = "langsmith not installed (uv sync --extra ui)"
        return False
    if not os.environ.get("LANGSMITH_API_KEY"):
        _reason = "LANGSMITH_API_KEY not set"
        return False
    if verify:
        ok, detail = _verify_key()
        if not ok:
            # Leave tracing OFF so the SDK never attempts a doomed ingest.
            os.environ["LANGSMITH_TRACING"] = "false"
            _reason = f"credentials rejected — {detail}"
            return False
    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ.setdefault("LANGSMITH_PROJECT", project)
    _enabled, _reason = True, None
    return True


def reason() -> str | None:
    """Why tracing is off, for logging and the UI badge."""
    return _reason


def sync_env() -> None:
    """Re-assert our decision over LANGSMITH_TRACING.

    Call after any load_dotenv(). A `LANGSMITH_TRACING=true` line in .env is
    read by the SDK directly, which would switch tracing on for CLI and batch
    runs that never called enable() — exactly what this module exists to
    prevent. dotenv re-introduces that value every time it loads, so the flag
    has to be re-stamped afterwards.
    """
    os.environ["LANGSMITH_TRACING"] = "true" if _enabled else "false"


def off():
    """A `with` block whose calls are never traced: for text visitors expect to stay private."""
    if not HAVE_LANGSMITH:
        import contextlib
        return contextlib.nullcontext()
    from langsmith.run_helpers import tracing_context
    return tracing_context(enabled=False)


def enabled() -> bool:
    return _enabled


def project() -> str | None:
    return os.environ.get("LANGSMITH_PROJECT") if _enabled else None


def traced(**kw):
    """@traceable when langsmith is installed, identity decorator otherwise.

    Safe to apply unconditionally: langsmith's own wrapper checks whether
    tracing is enabled at call time, so an un-enabled process pays ~nothing.
    """
    def deco(fn):
        return _traceable(**kw)(fn) if HAVE_LANGSMITH else fn
    return deco


def wrap_gemini_client(client):
    """Auto-instrument a google-genai client so generate_content shows up as a
    native LangSmith LLM run — real prompt/response rendering and token usage,
    rather than whatever we chose to log by hand.

    Covers generate_content / generate_content_stream only; embed_content is
    not wrapped, so the embedding span stays hand-rolled. Returns the client
    untouched if tracing is off or the wrapper is unavailable (it is marked
    beta upstream, so treat its absence as normal).
    """
    if not (_enabled and HAVE_LANGSMITH):
        return client
    try:
        import warnings

        from langsmith import wrappers
        with warnings.catch_warnings():      # its beta status is noted above
            warnings.filterwarnings("ignore", message=".*wrap_gemini is in beta.*")
            return wrappers.wrap_gemini(client, tracing_extra={
                "tags": ["gemini", "qcon-rag"],
                "metadata": {"integration": "google-genai"},
            })
    except Exception as e:                             # never break startup
        print(f"[tracing] wrap_gemini unavailable ({type(e).__name__}); "
              "falling back to manual spans")
        return client


def wrap_openai_client(client):
    """Same as wrap_gemini_client, for an OpenAI(-compatible) client."""
    if not (_enabled and HAVE_LANGSMITH):
        return client
    try:
        from langsmith import wrappers
        return wrappers.wrap_openai(client, tracing_extra={
            "tags": ["openai-compatible", "qcon-rag"],
            "metadata": {"integration": "openai"},
        })
    except Exception as e:                             # never break startup
        print(f"[tracing] wrap_openai unavailable ({type(e).__name__}); "
              "falling back to manual spans")
        return client


def trace_url() -> str | None:
    """Deep link to the current run, for surfacing in the UI."""
    if not _enabled:
        return None
    try:
        rt = get_current_run_tree()
        return rt.get_url() if rt else None
    except Exception:
        return None                                    # never break a request


# ---------------------------------------------------------------- serializers
def strip_self(inputs: dict) -> dict:
    """RagEngine isn't serializable and isn't interesting — drop it."""
    return {k: v for k, v in inputs.items() if k != "self"}


def summarize_hits(outputs) -> dict:
    """Chunk text is huge; log a readable ranking instead of the whole corpus."""
    hits = outputs.get("output") if isinstance(outputs, dict) else outputs
    if not isinstance(hits, list):
        return {"output": hits}
    return {"n": len(hits), "top": [
        {k: h.get(k) for k in ("rank", "title", "chunk_type", "similarity", "score")
         if h.get(k) is not None}
        for h in hits[:10] if isinstance(h, dict)]}


def summarize_retrieve(outputs) -> dict:
    r = outputs.get("output") if isinstance(outputs, dict) else outputs
    if not isinstance(r, dict):
        return {"output": r}
    return {
        "mode": r.get("mode"), "k": r.get("k"), "rrf_k": r.get("rrf_k"),
        "timings": r.get("timings"), "filters": r.get("filters"),
        "selected": [{"rank": s["rank"], "title": s["title"],
                      "dense_rank": s.get("dense_rank"), "bm25_rank": s.get("bm25_rank"),
                      "score": s.get("score")} for s in r.get("selected", [])],
        "near_misses": [{"rank": s["rank"], "title": s["title"]}
                        for s in r.get("near_misses", [])],
    }


def summarize_answer(outputs) -> dict:
    a = outputs.get("output") if isinstance(outputs, dict) else outputs
    if not isinstance(a, dict):
        return {"output": a}
    return {k: a.get(k) for k in
            ("answer", "model", "n_sessions", "prompt_tokens", "output_tokens",
             "generation_ms")}
