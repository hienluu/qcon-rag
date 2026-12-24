#!/usr/bin/env python3
"""Benchmark local embedding models on this project's own retrieval eval.

Reproduces the CLI `rag` retrieval that `make eval-fast` scores — same filters,
same BM25, same RRF fusion, same small-to-big collapse to sessions, same k —
with only the dense half swapped. Scores use eval_ragas.exact_metrics, so the
numbers are directly comparable to the committed Gemini baseline.

Dense search here is exact cosine over the filtered chunks in memory rather
than Chroma's HNSW; at 246 chunks the two rank identically.

  uv run --with sentence-transformers python bench_embeddings.py
  uv run --with sentence-transformers python bench_embeddings.py --models bge-small e5-small

Hosted models, side by side: the current Gemini model (embeddings.py) against
EMBEDDING_MODEL at EMBEDDING_BASE_URL (.env), dense-only and hybrid, on both
evalset.jsonl and atlas_evalset.jsonl. Reads the index's cache, changes nothing:

  .venv/bin/python bench_embeddings.py --api
"""
from __future__ import annotations

import argparse
import json
import pathlib
import time

import numpy as np

ROOT = pathlib.Path(__file__).parent

# name -> (HF id, query prefix, document prefix, extra kwargs)
# Prefixes are each model's documented asymmetric-retrieval convention; getting
# them wrong costs points silently, like mixing Gemini's task types.
CANDIDATES = {
    "bge-small": ("BAAI/bge-small-en-v1.5",
                  "Represent this sentence for searching relevant passages: ", "", {}),
    "e5-small": ("intfloat/e5-small-v2", "query: ", "passage: ", {}),
    "nomic-v1.5": ("nomic-ai/nomic-embed-text-v1.5", "search_query: ", "search_document: ",
                   {"trust_remote_code": True}),
    "embeddinggemma": ("google/embeddinggemma-300m",
                       "task: search result | query: ", "title: none | text: ", {}),
    "qwen3-0.6b": ("Qwen/Qwen3-Embedding-0.6B",
                   "Instruct: Given a question about conference talks, retrieve talk "
                   "descriptions that answer it\nQuery:", "", {}),
}
RRF_K, POOL, TOP_K = 60, 30, 8


def tokenize(s):
    import re
    return re.findall(r"[a-z0-9]+", s.lower())


def run(name, chunks, rows, embedder):
    from rank_bm25 import BM25Okapi
    from eval_ragas import exact_metrics

    t = time.perf_counter()
    D = embedder("doc", [c["text"] for c in chunks]) if embedder else None
    index_s = time.perf_counter() - t
    qtimes, per = [], []
    for row in rows:
        conf = row.get("conference")
        keep = [i for i, c in enumerate(chunks)
                if not conf or c["metadata"]["conference_id"] == conf]
        bm = BM25Okapi([tokenize(chunks[i]["text"]) for i in keep])
        s = bm.get_scores(tokenize(row["question"]))
        bm_rank = [keep[j] for j in np.argsort(s)[::-1][:POOL]]
        rankings = [bm_rank]
        if embedder:
            t = time.perf_counter()
            q = embedder("query", [row["question"]])[0]
            qtimes.append(time.perf_counter() - t)
            sims = D[keep] @ q
            rankings.append([keep[j] for j in np.argsort(-sims)[:POOL]])
        fused: dict[int, float] = {}
        for r in rankings:
            for rank, i in enumerate(r, 1):
                fused[i] = fused.get(i, 0.0) + 1.0 / (RRF_K + rank)
        sids = []
        for i, _ in sorted(fused.items(), key=lambda kv: -kv[1]):
            sid = chunks[i]["metadata"]["session_id"]
            if sid not in sids:
                sids.append(sid)
            if len(sids) == TOP_K:
                break
        per.append({"id": row["id"], **exact_metrics(row, sids, "")})
    scored = [p for p in per if p["recall"] is not None]
    return {"model": name, "recall": np.mean([p["recall"] for p in scored]),
            "mrr": np.mean([p["mrr"] for p in scored]), "n": len(scored),
            "index_s": index_s, "query_ms": 1000 * np.mean(qtimes) if qtimes else 0.0,
            "per": per}


def st_embedder(hf_id, qp, dp, kw):
    from sentence_transformers import SentenceTransformer
    import torch
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    m = SentenceTransformer(hf_id, device=dev, **kw)
    n_params = sum(p.numel() for p in m.parameters())

    def embed(kind, texts):
        pre = qp if kind == "query" else dp
        v = m.encode([pre + t for t in texts], batch_size=16, normalize_embeddings=True,
                     convert_to_numpy=True, show_progress_bar=False)
        return v.astype(np.float32)
    return embed, n_params, m.get_sentence_embedding_dimension(), m.max_seq_length


# ------------------------------------------------------------ hosted models (--api)
QWEN_QUERY = CANDIDATES["qwen3-0.6b"][1]        # same family, same instruction format
API_DIMS = (1024, 1536, 4096)


def _read(name):
    return [json.loads(l) for l in (ROOT / name).read_text().splitlines() if l.strip()]


def embed_gemini(chunks, questions):
    """[(name, docs, queries, seconds per query)] for the current model."""
    import os
    from google import genai
    import embeddings
    from index_sessions import embed_cached, with_rate_limit
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    D = embed_cached(client, [c["text"] for c in chunks], "RETRIEVAL_DOCUMENT")

    def one(q):
        t = time.perf_counter()              # inside the retry: waits aren't latency
        v = embeddings.embed_raw(client, [q], "RETRIEVAL_QUERY")[0]
        return v, time.perf_counter() - t
    one("warm up")
    got = [with_rate_limit(lambda q=q: one(q)) for q in questions]
    return [("gemini-1536", D, embeddings.normalize(np.stack([v for v, _ in got])),
             [t for _, t in got])]


def embed_openai(chunks, questions):
    """EMBEDDING_MODEL at each of API_DIMS, one after another so the sizes don't
    compete with each other for latency."""
    import os
    import embeddings
    from openai import OpenAI
    client = OpenAI(base_url=os.environ["EMBEDDING_BASE_URL"],
                    api_key=os.environ["LLM_API_KEY"], timeout=60)
    model = os.environ["EMBEDDING_MODEL"]
    texts = [c["text"] for c in chunks]

    def call(batch, dims):
        r = client.embeddings.create(model=model, input=batch, dimensions=dims)
        return [e.embedding for e in sorted(r.data, key=lambda e: e.index)]
    out = []
    for dims in API_DIMS:
        D = [v for i in range(0, len(texts), 64) for v in call(texts[i:i + 64], dims)]
        Q, lat = [], []
        for q in questions:
            t = time.perf_counter()
            Q += call([QWEN_QUERY + q], dims)
            lat.append(time.perf_counter() - t)
        out.append((f"{model.split('/')[-1]}-{dims}",
                    embeddings.normalize(np.asarray(D, dtype=np.float32)),
                    embeddings.normalize(np.asarray(Q, dtype=np.float32)), lat))
    return out


def rank_sessions(chunks, row, D, q, mode, pool, k, bm_cache, bm25_weight=1.0):
    from rank_bm25 import BM25Okapi
    conf = row.get("conference")
    if conf not in bm_cache:
        keep = [i for i, c in enumerate(chunks)
                if not conf or c["metadata"]["conference_id"] == conf]
        bm_cache[conf] = keep, BM25Okapi([tokenize(chunks[i]["text"]) for i in keep])
    keep, bm = bm_cache[conf]
    rankings = []
    if mode != "bm25":
        rankings.append((1.0, [keep[j] for j in np.argsort(-(D[keep] @ q))[:pool]]))
    if mode != "dense":
        s = bm.get_scores(tokenize(row["question"]))
        rankings.append((bm25_weight, [keep[j] for j in np.argsort(s)[::-1][:pool]]))
    fused: dict[int, float] = {}
    for w, r in rankings:
        for rank, i in enumerate(r, 1):
            fused[i] = fused.get(i, 0.0) + w / (RRF_K + rank)
    order = sorted(fused, key=lambda i: -fused[i])
    return list(dict.fromkeys(chunks[i]["metadata"]["session_id"] for i in order))[:k]


def main_api():
    from concurrent.futures import ThreadPoolExecutor
    from dotenv import load_dotenv
    import tracing
    from ask import BM25_WEIGHT
    from eval_ragas import exact_metrics
    load_dotenv(ROOT / ".env")
    tracing.sync_env()

    chunks = _read("chunks.jsonl")
    # Pool, depth and BM25 weight match what each path really uses: answer.py, ask.py.
    sets = {"evalset": ([r for r in _read("evalset.jsonl") if r["gold_session_ids"]], POOL, TOP_K, 1.0),
            "atlas": ([{**r, "gold_session_ids": r["expected"], "answerable": True}
                       for r in _read("atlas_evalset.jsonl") if r["expected"]], 60, 12, BM25_WEIGHT)}
    known = {c["metadata"]["session_id"] for c in chunks}
    stale = {g for rows, *_ in sets.values() for r in rows for g in r["gold_session_ids"]} - known
    if stale:
        raise SystemExit(f"expected talks missing from the index: {sorted(stale)}")
    questions = [r["question"] for rows, *_ in sets.values() for r in rows]

    with ThreadPoolExecutor(2) as ex:           # one thread per provider
        jobs = [ex.submit(f, chunks, questions) for f in (embed_gemini, embed_openai)]
        models = [m for j in jobs for m in j.result()]

    results, bm_cache = [], {}
    runs = [("bm25", None, None, None, ["bm25"])] + [(*m, ["dense", "hybrid"]) for m in models]
    for name, D, Q, lat, modes in runs:
        for mode in modes:
            n = 0
            for sname, (rows, pool, k, w) in sets.items():
                per = []
                for row in rows:
                    got = rank_sessions(chunks, row, D, None if Q is None else Q[n], mode,
                                        pool, k, bm_cache, w)
                    m = exact_metrics(row, got, "")
                    per.append({"id": row["id"], "recall": m["recall"], "mrr": m["mrr"], "got": got})
                    n += 1
                results.append({"model": name, "mode": mode, "set": sname, "k": k, "per": per,
                                "latency_s": lat})

    base = {(r["mode"], r["set"]): r for r in results if r["model"].startswith("gemini")}
    rng = np.random.default_rng(0)
    for sname, (rows, _, k, w) in sets.items():
        print(f"\n{sname}: {len(rows)} questions, recall@{k}, BM25 weight {w}; W/L and 95% interval vs gemini, same mode")
        print(f"{'model':26s} {'mode':7s} {'recall':>6s} {'mrr':>6s}  {'recall W/L':>10s} {'diff [95%]':>24s}"
              f"  {'mrr W/L':>8s} {'diff [95%]':>24s}")
        for r in (r for r in results if r["set"] == sname):
            line = f"{r['model']:26s} {r['mode']:7s}"
            line += "".join(f" {np.mean([p[m] for p in r['per']]):6.3f}" for m in ("recall", "mrr"))
            b = base.get((r["mode"], sname))
            if b and b is not r:
                for m in ("recall", "mrr"):
                    d = np.array([p[m] - q[m] for p, q in zip(r["per"], b["per"])])
                    boot = d[rng.integers(0, len(d), (10000, len(d)))].mean(axis=1)
                    lo, hi = np.percentile(boot, [2.5, 97.5])
                    line += (f"  {(d > 1e-9).sum():4d}/{(d < -1e-9).sum():<4d}"
                             f" {d.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]")
            print(line)
    print("\nquery latency from this machine, one at a time")
    for name, _, _, lat in models:
        print(f"{name:26s} median {1000*np.median(lat):.0f}ms  p95 {1000*np.percentile(lat, 95):.0f}ms"
              f"  max {1000*max(lat):.0f}ms  n={len(lat)}")
    out = ROOT / "bench_embeddings_api.json"
    out.write_text(json.dumps(results, indent=1))
    print(f"\nper-question detail -> {out.name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", default=list(CANDIDATES))
    ap.add_argument("--api", action="store_true",
                    help="compare hosted models: Gemini vs EMBEDDING_MODEL in .env")
    a = ap.parse_args()
    if a.api:
        return main_api()

    chunks = [json.loads(l) for l in (ROOT / "chunks.jsonl").read_text().splitlines() if l.strip()]
    rows = [json.loads(l) for l in (ROOT / "evalset.jsonl").read_text().splitlines() if l.strip()]
    lens = sorted(len(c["text"]) for c in chunks)
    print(f"{len(chunks)} chunks (chars p50={lens[len(lens)//2]} max={lens[-1]}), "
          f"{len(rows)} questions\n")

    results = [run("bm25-only (floor)", chunks, rows, None)]
    results[-1].update(params="-", dims="-", max_seq="-")
    for name in a.models:
        hf, qp, dp, kw = CANDIDATES[name]
        try:
            t = time.perf_counter()
            emb, n, d, ms = st_embedder(hf, qp, dp, kw)
            load_s = time.perf_counter() - t
        except Exception as e:
            print(f"  {name}: could not load ({type(e).__name__}: {str(e)[:160]})")
            continue
        r = run(name, chunks, rows, emb)
        r.update(params=f"{n/1e6:.0f}M", dims=d, max_seq=ms, load_s=load_s)
        results.append(r)
        print(f"  {name:16s} recall={r['recall']:.3f} mrr={r['mrr']:.3f} "
              f"index={r['index_s']:.1f}s query={r['query_ms']:.0f}ms")

    print(f"\n{'model':18s} {'params':>7s} {'dims':>5s} {'maxtok':>6s} {'recall':>7s} "
          f"{'mrr':>6s} {'index':>7s} {'query':>7s}")
    print(f"{'gemini (committed)':18s} {'-':>7s} {1536:>5d} {'2048':>6s} {0.814:7.3f} {0.890:6.3f}")
    for r in results:
        print(f"{r['model']:18s} {str(r['params']):>7s} {str(r['dims']):>5s} {str(r['max_seq']):>6s} "
              f"{r['recall']:7.3f} {r['mrr']:6.3f} {r['index_s']:6.1f}s {r['query_ms']:5.0f}ms")
    out = ROOT / "bench_embeddings.json"
    out.write_text(json.dumps([{k: (float(v) if isinstance(v, np.floating) else v)
                                for k, v in r.items()} for r in results], indent=1))
    print(f"\nper-question detail -> {out.name}")


if __name__ == "__main__":
    main()
