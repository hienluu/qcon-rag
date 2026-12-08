#!/usr/bin/env python3
"""RagEngine — the retrieval pipeline with full introspection.

Everything the UI shows comes from here. Unlike search.py (which answers "what
matched?"), this module answers "why did it match, and what would have matched
if you'd turned a knob?" — per-retriever ranks, BM25 term-level IDF
contributions, RRF arithmetic, and the near-misses that fell outside top-k.

State (chunks, BM25 index, Chroma collection, Gemini client) is built once and
reused across requests.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import time

import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import types

import tracing
from sitemaps import conferences

ROOT = pathlib.Path(__file__).parent
CHUNKS = ROOT / "chunks.jsonl"
CHROMA_DIR = ROOT / "chroma"
COLLECTION = "qcon_sessions"

EMBED_MODEL = "gemini-embedding-001"
# Generation goes through llm.py (Gemini or an OpenAI-compatible endpoint);
# embeddings below stay on Gemini because the index was built with them.
import llm  # noqa: E402
GEN_MODEL = llm.model_name("fast")
DIMS = 1536

# Metadata fields a query can be narrowed on. One list drives both the Chroma
# `where` and the BM25 pre-filter, so a filter can't reach only one retriever.
FILTER_FIELDS = ("conference_id", "date", "kind")

SYSTEM = """You answer questions about QCon 2026 conference programs (QCon London,
March 2026; QCon AI Boston, June 2026; QCon San Francisco, November 2026; and QCon AI New York, December 2026).

Rules:
- Use ONLY the sessions provided in the context. Never invent a talk, speaker, time, or room.
- Cite every claim with the session's bracketed number, e.g. [3].
- If the context does not contain the answer, say so plainly rather than guessing.
- Be concise. Prefer a short list of relevant talks over prose.
- When the question is about scheduling (day, time, room), state those details explicitly.
- Each session names its conference; if the question names one, ignore sessions from the others."""


def tokenize(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", s.lower())


class RagEngine:
    def __init__(self) -> None:
        load_dotenv(ROOT / ".env")
        tracing.sync_env()      # .env may carry LANGSMITH_TRACING; we decide, not it
        from rank_bm25 import BM25Okapi
        import chromadb

        # chunks.jsonl and chroma/ are build outputs (gitignored), so a fresh
        # clone has neither. Say how to make them instead of a bare traceback.
        missing = [p.name for p in (CHUNKS, CHROMA_DIR) if not p.exists()]
        if missing:
            raise FileNotFoundError(
                f"No search index ({', '.join(missing)} missing). These are built locally, "
                "not stored in git: run `make index` (needs GEMINI_API_KEY in .env).")
        if not os.environ.get("GEMINI_API_KEY"):
            raise RuntimeError("GEMINI_API_KEY is not set: copy .env.example to .env and add it.")

        self.chunks = [json.loads(l) for l in CHUNKS.read_text().splitlines() if l.strip()]
        self.by_id = {c["id"]: c for c in self.chunks}
        self.sessions = {r["id"]: r for r in conferences.load_all()}
        self.corpus_tokens = [tokenize(c["text"]) for c in self.chunks]
        self.bm25 = BM25Okapi(self.corpus_tokens)
        self.col = chromadb.PersistentClient(path=str(CHROMA_DIR)).get_collection(COLLECTION)
        # wrap_gemini() turns generate_content into a native LangSmith LLM run;
        # a no-op when tracing is off, so the CLI path is unaffected.
        self.client = tracing.wrap_gemini_client(
            genai.Client(api_key=os.environ["GEMINI_API_KEY"]))

    # ---------------------------------------------------------------- helpers
    @staticmethod
    def _where(filters: dict):
        """Chroma takes one top-level operator, so several terms need $and."""
        terms = [{f: v} for f, v in filters.items() if v]
        return terms[0] if len(terms) == 1 else ({"$and": terms} if terms else None)

    def _keep(self, filters: dict) -> list[int]:
        """Same filters for BM25: narrow the corpus before scoring."""
        active = {f: v for f, v in filters.items() if v}
        return [i for i, c in enumerate(self.chunks)
                if all(c["metadata"].get(f) == v for f, v in active.items())]

    def _row(self, chunk_id: str) -> dict:
        c = self.by_id[chunk_id]
        m = c["metadata"]
        return {"chunk_id": chunk_id, "session_id": m["session_id"], "title": m["title"],
                "chunk_type": m["chunk_type"], "speakers": m["speakers"],
                "date": m["date"], "start_time": m["start_time"], "location": m["location"],
                "kind": m["kind"], "topics": m["topics"], "url": m["url"],
                "conference_id": m.get("conference_id", ""),
                "text": c["text"]}

    def bm25_explain(self, query: str, chunk_index: int) -> list[dict]:
        """Per-term IDF contribution, so a ranking is inspectable rather than magic."""
        bm, out = self.bm25, []
        freqs = bm.doc_freqs[chunk_index]
        dl, avgdl = bm.doc_len[chunk_index], bm.avgdl
        for term in dict.fromkeys(tokenize(query)):
            tf = freqs.get(term, 0)
            idf = bm.idf.get(term, 0.0)
            denom = tf + bm.k1 * (1 - bm.b + bm.b * dl / avgdl)
            contrib = (idf * tf * (bm.k1 + 1) / denom) if denom else 0.0
            out.append({"term": term, "idf": round(idf, 3), "tf": tf,
                        "contribution": round(contrib, 3)})
        return sorted(out, key=lambda t: -t["contribution"])

    # ---------------------------------------------------------------- retrieve
    # Each stage is traced separately so a LangSmith run reads as the pipeline
    # itself: embed -> dense -> bm25 -> fuse. Bulky values (vectors, full chunk
    # text) are stripped by the process_* hooks; a trace should be readable.
    @tracing.traced(run_type="embedding", name="embed_query",
                    process_inputs=tracing.strip_self,
                    process_outputs=lambda o: {"dims": DIMS, "model": EMBED_MODEL,
                                               "task_type": "RETRIEVAL_QUERY"})
    def _embed(self, query: str):
        r = self.client.models.embed_content(
            model=EMBED_MODEL, contents=[query],
            config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY",
                                            output_dimensionality=DIMS))
        v = np.asarray(r.embeddings[0].values, dtype=np.float32)
        raw_norm = float(np.linalg.norm(v))
        return v / raw_norm, raw_norm

    @tracing.traced(run_type="retriever", name="dense_search",
                    process_inputs=lambda i: {k: v for k, v in i.items()
                                              if k not in ("self", "vec", "keep_ids")},
                    process_outputs=tracing.summarize_hits)
    def _dense_search(self, vec, pool: int, filters: dict, keep_ids: set) -> list[dict]:
        res = self.col.query(query_embeddings=[vec.tolist()],
                             n_results=min(pool, max(1, len(keep_ids))),
                             where=self._where(filters))
        out = []
        for rank, (cid, dist) in enumerate(zip(res["ids"][0], res["distances"][0]), 1):
            if cid in keep_ids:
                out.append({**self._row(cid), "rank": rank,
                            "distance": round(float(dist), 4),
                            "similarity": round(1 - float(dist), 4)})
        return out

    @tracing.traced(run_type="retriever", name="bm25_search",
                    process_inputs=lambda i: {k: v for k, v in i.items()
                                              if k not in ("self", "keep_idx")},
                    process_outputs=tracing.summarize_hits)
    def _bm25_search(self, query: str, pool: int, keep_idx: list[int]) -> list[dict]:
        scores = self.bm25.get_scores(tokenize(query))
        keep = set(keep_idx)
        order = [i for i in np.argsort(scores)[::-1] if i in keep][:pool]
        out = []
        for rank, i in enumerate(order, 1):
            cid = self.chunks[i]["id"]
            out.append({**self._row(cid), "rank": rank,
                        "score": round(float(scores[i]), 3),
                        "terms": self.bm25_explain(query, i)})
        return out

    @tracing.traced(run_type="chain", name="rrf_fuse",
                    process_inputs=lambda i: {"rrf_k": i.get("rrf_k"),
                                              "bm25_weight": i.get("bm25_weight", 1.0),
                                              "n_dense": len(i.get("dense") or []),
                                              "n_bm25": len(i.get("lex") or [])},
                    process_outputs=tracing.summarize_hits)
    def _fuse(self, dense: list[dict], lex: list[dict], rrf_k: int,
              bm25_weight: float = 1.0) -> list[dict]:
        dr = {d["chunk_id"]: d["rank"] for d in dense}
        br = {b["chunk_id"]: b["rank"] for b in lex}
        fused_scores: dict[str, dict] = {}
        for cid in set(dr) | set(br):
            cd = 1.0 / (rrf_k + dr[cid]) if cid in dr else 0.0
            cb = bm25_weight / (rrf_k + br[cid]) if cid in br else 0.0
            fused_scores[cid] = {"dense_rank": dr.get(cid), "bm25_rank": br.get(cid),
                                 "dense_contrib": cd, "bm25_contrib": cb,
                                 "score": cd + cb}
        ranked = sorted(fused_scores.items(), key=lambda kv: -kv[1]["score"])

        # collapse chunks -> sessions (small-to-big), keeping the best chunk
        fused, seen = [], set()
        for cid, info in ranked:
            sid = self.by_id[cid]["metadata"]["session_id"]
            if sid in seen:
                continue
            seen.add(sid)
            fused.append({**self._row(cid), **{kk: (round(v, 6) if isinstance(v, float) else v)
                                               for kk, v in info.items()},
                          "rank": len(fused) + 1})
        return fused

    @tracing.traced(run_type="chain", name="rag.retrieve",
                    process_inputs=tracing.strip_self,
                    process_outputs=tracing.summarize_retrieve)
    def retrieve(self, query: str, k: int = 8, pool: int = 30, rrf_k: int = 60,
                 mode: str = "hybrid", bm25_weight: float = 1.0, date: str | None = None,
                 kind: str | None = None, conference: str | None = None) -> dict:
        t_all = time.perf_counter()
        filters = dict(zip(FILTER_FIELDS, (conference, date, kind)))
        keep_idx = self._keep(filters)
        keep_ids = {self.chunks[i]["id"] for i in keep_idx}
        timings: dict[str, float] = {}

        dense: list[dict] = []
        embedding_info = None
        if mode in ("hybrid", "dense"):
            t = time.perf_counter()
            v, raw_norm = self._embed(query)
            timings["embed_ms"] = (time.perf_counter() - t) * 1000
            embedding_info = {"model": EMBED_MODEL, "dims": DIMS,
                              "task_type": "RETRIEVAL_QUERY",
                              "raw_norm": round(raw_norm, 4),
                              "preview": [round(float(x), 4) for x in v[:32]]}
            t = time.perf_counter()
            dense = self._dense_search(v, pool, filters, keep_ids)
            timings["dense_ms"] = (time.perf_counter() - t) * 1000

        lex: list[dict] = []
        if mode in ("hybrid", "bm25"):
            t = time.perf_counter()
            lex = self._bm25_search(query, pool, keep_idx)
            timings["bm25_ms"] = (time.perf_counter() - t) * 1000

        t = time.perf_counter()
        fused = self._fuse(dense, lex, rrf_k, bm25_weight)
        timings["fuse_ms"] = (time.perf_counter() - t) * 1000

        selected, near_misses = fused[:k], fused[k:k + 5]
        timings["total_ms"] = (time.perf_counter() - t_all) * 1000

        return {"query": query, "mode": mode, "k": k, "pool": pool, "rrf_k": rrf_k,
                "bm25_weight": bm25_weight,
                "filters": {"conference": conference, "date": date, "kind": kind},
                "embedding": embedding_info,
                "timings": {kk: round(v, 1) for kk, v in timings.items()},
                "dense": dense[:pool], "bm25": lex[:pool],
                "selected": selected, "near_misses": near_misses,
                "trace_url": tracing.trace_url(),
                "corpus": {"chunks": len(self.chunks), "sessions": len(self.sessions),
                           "after_filter": len(keep_idx)}}

    # ------------------------------------------------------------------ answer
    def render_session(self, rec: dict, n: int) -> str:
        names = ", ".join(s["name"] for s in rec["speakers"] if s.get("name")) or "—"
        when = " ".join(x for x in (rec.get("day_of_week"), rec.get("date"),
                                    rec.get("start_time"), rec.get("timezone")) if x)
        lines = [f"[{n}] {rec['title']}  ({rec['kind']}, {rec['conference']} {rec['year']})",
                 f"    Speakers: {names}",
                 f"    When: {when} · {rec.get('duration_minutes') or '?'} min · {rec.get('location') or '?'}"]
        if rec.get("track"):
            lines.append(f"    Track: {rec['track']}")
        if rec.get("topics"):
            lines.append(f"    Topics: {', '.join(rec['topics'])}")
        lines.append(f"    URL: {rec['url']}")
        if rec.get("abstract"):
            lines.append(f"    Abstract: {rec['abstract']}")
        return "\n".join(lines)

    @tracing.traced(run_type="chain", name="generate_answer",
                    process_inputs=tracing.strip_self,
                    process_outputs=tracing.summarize_answer)
    def answer(self, query: str, session_ids: list[str], full_context: bool = False) -> dict:
        recs = (list(self.sessions.values()) if full_context
                else [self.sessions[s] for s in session_ids if s in self.sessions])
        ctx = "\n\n".join(self.render_session(r, i) for i, r in enumerate(recs, 1))
        prompt = f"Conference sessions:\n\n{ctx}\n\nQuestion: {query}"

        t = time.perf_counter()
        res = llm.generate(prompt, system=SYSTEM, temperature=0.0)
        ms = (time.perf_counter() - t) * 1000
        return {"answer": res.text, "prompt": prompt,
                "system": SYSTEM, "model": res.model,
                "n_sessions": len(recs), "generation_ms": round(ms, 1),
                "prompt_tokens": res.prompt_tokens,
                "output_tokens": res.output_tokens,
                "trace_url": tracing.trace_url(),
                "citations": [{"n": i, "session_id": r["id"], "title": r["title"],
                               "url": r["url"]} for i, r in enumerate(recs, 1)]}

    def stats(self) -> dict:
        import collections
        recs = list(self.sessions.values())
        return {
            "sessions": len(recs), "chunks": len(self.chunks),
            "dims": DIMS, "embed_model": EMBED_MODEL, "gen_model": GEN_MODEL,
            "llm": llm.describe(),
            "chunk_types": dict(collections.Counter(c["metadata"]["chunk_type"] for c in self.chunks)),
            "dates": sorted({r["date"] for r in recs if r["date"]}),
            "kinds": dict(collections.Counter(r["kind"] for r in recs)),
            "conferences": dict(collections.Counter(r.get("conference_id") for r in recs)),
            "locations": sorted({r["location"] for r in recs if r["location"]}),
        }
