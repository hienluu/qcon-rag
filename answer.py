#!/usr/bin/env python3
"""Answer questions about QCon 2026 sessions (Boston + SF), two ways.

  rag   retrieve with hybrid search, feed only the matched sessions
  full  stuff the entire ~45K-token catalog into the prompt

Both use the same model, prompt, and citation format, so the only variable is
what context they see. `--compare` runs both and prints tokens + latency.

  python answer.py "which talks cover evals?"
  python answer.py "what should I see on day 2?" --mode full
  python answer.py "who is speaking about MCP?" --compare
  python answer.py "what's on the first morning?" --conference sf-2026
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import time

from dotenv import load_dotenv

import tracing
from google import genai
from google.genai import types

ROOT = pathlib.Path(__file__).parent
from engine import GEN_MODEL as MODEL   # single source of truth
from engine import SYSTEM               # one prompt for CLI and UI paths
from sitemaps import conferences
TOP_K = 8

def load_sessions() -> dict[str, dict]:
    return {r["id"]: r for r in conferences.load_all()}


def render_session(rec: dict, n: int, abstract: bool = True) -> str:
    names = ", ".join(s["name"] for s in rec["speakers"] if s.get("name")) or "—"
    when = " ".join(x for x in (rec.get("day_of_week"), rec.get("date"),
                                rec.get("start_time"), rec.get("timezone")) if x)
    lines = [
        f"[{n}] {rec['title']}  ({rec['kind']}, {rec['conference']} {rec['year']})",
        f"    Speakers: {names}",
        f"    When: {when} · {rec.get('duration_minutes') or '?'} min · {rec.get('location') or '?'}",
    ]
    if rec.get("track"):
        lines.append(f"    Track: {rec['track']}")
    if rec.get("topics"):
        lines.append(f"    Topics: {', '.join(rec['topics'])}")
    lines.append(f"    URL: {rec['url']}")
    if abstract and rec.get("abstract"):
        lines.append(f"    Abstract: {rec['abstract']}")
    return "\n".join(lines)


def build_context(mode: str, query: str, sessions: dict[str, dict],
                  conference: str | None = None) -> tuple[str, list[dict]]:
    if mode == "full":
        used = [r for r in sessions.values()
                if not conference or r.get("conference_id") == conference]
    else:
        from search import search
        hits = search(query, k=TOP_K, conference=conference)
        used = [sessions[h["session_id"]] for h in hits if h["session_id"] in sessions]
    ctx = "\n\n".join(render_session(r, i) for i, r in enumerate(used, 1))
    return ctx, used


def ask(client: genai.Client, mode: str, query: str,
        sessions: dict[str, dict], conference: str | None = None) -> dict:
    t0 = time.perf_counter()
    ctx, used = build_context(mode, query, sessions, conference)
    t_retrieval = time.perf_counter() - t0

    t1 = time.perf_counter()
    resp = client.models.generate_content(
        model=MODEL,
        contents=f"Conference sessions:\n\n{ctx}\n\nQuestion: {query}",
        config=types.GenerateContentConfig(system_instruction=SYSTEM, temperature=0.0))
    t_gen = time.perf_counter() - t1

    u = resp.usage_metadata
    return {"mode": mode, "text": (resp.text or "").strip(), "n_sessions": len(used),
            "prompt_tokens": u.prompt_token_count, "output_tokens": u.candidates_token_count,
            "retrieval_s": t_retrieval, "generation_s": t_gen, "sessions": used}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--mode", choices=["rag", "full"], default="rag")
    ap.add_argument("--compare", action="store_true", help="run both modes")
    ap.add_argument("--conference", choices=list(conferences.CONFERENCES),
                    help="restrict to one conference (default: all)")
    a = ap.parse_args()

    load_dotenv(ROOT / ".env")
    tracing.sync_env()          # CLI path never traces; see tracing.py
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    sessions = load_sessions()

    for mode in (["rag", "full"] if a.compare else [a.mode]):
        r = ask(client, mode, a.query, sessions, a.conference)
        print(f"\n{'=' * 72}\n{r['mode'].upper()}  "
              f"{r['n_sessions']} sessions in context · "
              f"{r['prompt_tokens']:,} prompt + {r['output_tokens']:,} output tokens · "
              f"retrieval {r['retrieval_s']:.2f}s · generation {r['generation_s']:.2f}s\n{'=' * 72}")
        print(r["text"])


if __name__ == "__main__":
    main()
