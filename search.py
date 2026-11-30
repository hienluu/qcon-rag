#!/usr/bin/env python3
"""Hybrid search over the indexed QCon sessions: dense (Chroma) + BM25, fused with RRF.

Dense retrieval catches paraphrase ("how do I keep agents alive across restarts"
-> durable runtimes); BM25 catches the rare exact tokens dense vectors are weak
at (KV cache, MCP, Ray, twemproxy). RRF fuses on rank, so the two scorers need
no calibration against each other.

  python search.py "durable agent state" --k 5
  python search.py "evals" --date 2026-06-02 --kind presentation
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re

import numpy as np
from dotenv import load_dotenv

import tracing
from sitemaps import conferences
from google import genai
from google.genai import types

ROOT = pathlib.Path(__file__).parent
CHUNKS = ROOT / "chunks.jsonl"
CHROMA_DIR = ROOT / "chroma"
COLLECTION = "qcon_sessions"
MODEL = "gemini-embedding-001"
DIMS = 1536
RRF_K = 60          # standard RRF damping constant


def tokenize(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", s.lower())


def embed_query(client: genai.Client, q: str) -> list[float]:
    r = client.models.embed_content(
        model=MODEL, contents=[q],
        # asymmetric model: queries must NOT use RETRIEVAL_DOCUMENT
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY",
                                        output_dimensionality=DIMS))
    v = np.asarray(r.embeddings[0].values, dtype=np.float32)
    return (v / np.linalg.norm(v)).tolist()


def rrf(*rankings: list[str], k: int = RRF_K) -> dict[str, float]:
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, cid in enumerate(ranking, 1):
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
    return scores


def search(query: str, k: int = 5, pool: int = 30,
           date: str | None = None, kind: str | None = None,
           conference: str | None = None) -> list[dict]:
    load_dotenv(ROOT / ".env")
    tracing.sync_env()          # CLI path never traces; see tracing.py
    chunks = [json.loads(l) for l in CHUNKS.read_text().splitlines() if l.strip()]

    # One filter set for both retrievers: BM25 scores only the kept chunks,
    # Chroma gets the same terms as `where`.
    filters = {f: v for f, v in (("conference_id", conference), ("date", date),
                                 ("kind", kind)) if v}
    keep = [c for c in chunks
            if all(c["metadata"].get(f) == v for f, v in filters.items())]
    if not keep:
        return []
    by_id = {c["id"]: c for c in keep}

    # --- lexical ---
    from rank_bm25 import BM25Okapi
    bm = BM25Okapi([tokenize(c["text"]) for c in keep])
    bm_scores = bm.get_scores(tokenize(query))
    bm_rank = [keep[i]["id"] for i in np.argsort(bm_scores)[::-1][:pool]]

    # --- dense ---
    import chromadb
    col = chromadb.PersistentClient(path=str(CHROMA_DIR)).get_collection(COLLECTION)
    # Chroma takes one operator at the top level, so multiple terms need $and
    terms = [{f: v} for f, v in filters.items()]
    where = terms[0] if len(terms) == 1 else ({"$and": terms} if terms else None)
    res = col.query(query_embeddings=[embed_query(genai.Client(
                        api_key=os.environ["GEMINI_API_KEY"]), query)],
                    n_results=min(pool, len(keep)),
                    where=where)
    vec_rank = [cid for cid in res["ids"][0] if cid in by_id]

    fused = rrf(vec_rank, bm_rank)

    # small-to-big: rank chunks, but return one row per session
    best: dict[str, dict] = {}
    for cid, score in sorted(fused.items(), key=lambda kv: -kv[1]):
        c = by_id[cid]
        sid = c["metadata"]["session_id"]
        if sid not in best:
            best[sid] = {"score": score, "chunk_id": cid,
                         "matched": c["metadata"]["chunk_type"],
                         "in_vec": cid in vec_rank, "in_bm25": cid in bm_rank,
                         **c["metadata"]}
    return sorted(best.values(), key=lambda r: -r["score"])[:k]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--date", help="e.g. 2026-06-01")
    ap.add_argument("--kind", choices=["presentation", "keynote"])
    ap.add_argument("--conference", choices=list(conferences.CONFERENCES))
    a = ap.parse_args()

    hits = search(a.query, k=a.k, date=a.date, kind=a.kind, conference=a.conference)
    if not hits:
        print("no matches")
        return
    for i, h in enumerate(hits, 1):
        src = "+".join(x for x, on in (("vec", h["in_vec"]), ("bm25", h["in_bm25"])) if on)
        print(f"\n{i}. {h['title']}  [{h['score']:.4f} via {src}, matched {h['matched']}]")
        print(f"   {h['speakers'] or '—'}")
        print(f"   {h['day_of_week']} {h['date']} {h['start_time']} · {h['location']}"
              f" · {h['duration_minutes']}min · {h['kind']}")
        if h["topics"]:
            print(f"   topics: {h['topics']}")
        print(f"   {h['url']}")


if __name__ == "__main__":
    main()
