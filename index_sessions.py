#!/usr/bin/env python3
"""Render sessions.jsonl into retrieval chunks, embed them, and index.

Two artifacts come out of this:
  chroma/            persistent Chroma collection (cosine, gemini-embedding-001 @1536d)
  chunks.jsonl       the rendered chunk text + metadata, so BM25 can be rebuilt
                     at query time without re-embedding

Document vectors are cached in embed_cache/ (gitignored), one file per model,
dimension and task type, keyed by a hash of the chunk text. A re-index only
pays for chunks that are new or changed, and vectors from different embedding
models never mix: switching models starts a new cache file.

Chunking follows the corpus shape: a talk is ~690 tokens at the median, so one
chunk per talk is the default. Speaker bios become their own chunks (different
retrieval target), and abstracts past MAX_CHARS split on paragraph boundaries.
Every chunk repeats a context header so it stays anchored to its talk.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import time

import numpy as np
from dotenv import load_dotenv

import tracing
from sitemaps import conferences
from google import genai
from google.genai import types

ROOT = pathlib.Path(__file__).parent
CHUNKS_OUT = ROOT / "chunks.jsonl"
CHROMA_DIR = ROOT / "chroma"
COLLECTION = "qcon_sessions"
CACHE_DIR = ROOT / "embed_cache"

MODEL = "gemini-embedding-001"
DIMS = 1536
BATCH = 32
MAX_CHARS = 3000          # split abstracts longer than this on paragraph bounds


# --------------------------------------------------------------------------
# rendering: JSON record -> natural-language chunk text
# --------------------------------------------------------------------------
def header(rec: dict) -> str:
    """Context line repeated on every chunk of a session."""
    bits = [rec["title"] or rec["slug"]]
    names = [s["name"] for s in rec["speakers"] if s.get("name")]
    who = f" by {', '.join(names)}" if names else ""
    bits.append(f"{rec['conference']} {rec['year']} {rec['kind']}{who}.")
    when = ", ".join(x for x in (
        rec.get("day_of_week"), rec.get("date"),
        f"{rec['start_time']} {rec['timezone'] or ''}".strip() if rec.get("start_time") else None,
        f"{rec['duration_minutes']} min" if rec.get("duration_minutes") else None,
        rec.get("location")) if x)
    if when:
        bits.append(when + ".")
    if rec.get("track"):
        bits.append(f"Track: {rec['track']}.")
    if rec.get("topics"):
        bits.append("Topics: " + ", ".join(rec["topics"]) + ".")
    return "\n".join(bits)


def group_paragraphs(paras: list[str], limit: int = MAX_CHARS) -> list[str]:
    """Pack paragraphs into groups under `limit` chars without splitting one."""
    groups, cur, n = [], [], 0
    for p in paras:
        if cur and n + len(p) > limit:
            groups.append("\n\n".join(cur))
            cur, n = [], 0
        cur.append(p)
        n += len(p)
    if cur:
        groups.append("\n\n".join(cur))
    return groups


def render_chunks(rec: dict) -> list[dict]:
    hdr = header(rec)
    names = [s["name"] for s in rec["speakers"] if s.get("name")]
    meta_common = {
        "session_id": rec["id"],
        "conference_id": rec.get("conference_id") or "",
        "track": rec.get("track") or "",
        "url": rec["url"] or "",
        "title": rec["title"] or "",
        "kind": rec["kind"],
        "date": rec.get("date") or "",
        "day_of_week": rec.get("day_of_week") or "",
        "start_time": rec.get("start_time") or "",
        "duration_minutes": rec.get("duration_minutes") or 0,
        "location": rec.get("location") or "",
        # Chroma metadata must be scalar, so lists are joined
        "topics": ", ".join(rec.get("topics") or []),
        "speakers": ", ".join(names),
    }

    chunks = []
    paras = rec.get("abstract_paragraphs") or ([rec["abstract"]] if rec.get("abstract") else [])
    # Unconference slots have no abstract and no speaker. Without this they get
    # zero chunks and search can never surface them, though they're on the
    # schedule. The header alone (title, track, time, room) is the whole record.
    for i, body in enumerate(group_paragraphs(paras) or [""]):
        chunks.append({
            "id": f"{rec['id']}#abstract-{i}",
            "text": f"{hdr}\n\n{body}" if body else hdr,
            "metadata": {**meta_common, "chunk_type": "abstract", "chunk_index": i},
        })

    for i, sp in enumerate(rec["speakers"]):
        if not sp.get("bio"):
            continue
        who = sp["name"] or "Speaker"
        tag = f" — {sp['tagline']}" if sp.get("tagline") else ""
        chunks.append({
            "id": f"{rec['id']}#speaker-{i}",
            "text": f"{hdr}\n\nSpeaker: {who}{tag}\n\n{sp['bio']}",
            "metadata": {**meta_common, "chunk_type": "speaker",
                         "chunk_index": i, "speaker_name": who},
        })
    return chunks


# --------------------------------------------------------------------------
def embed(client: genai.Client, texts: list[str], task: str) -> np.ndarray:
    """Embed with L2 normalization — required because truncated MRL dims
    (1536 < 3072) come back un-normalized, and Chroma cosine expects unit norm."""
    out = []
    for i in range(0, len(texts), BATCH):
        batch = texts[i:i + BATCH]
        resp = with_rate_limit(lambda: client.models.embed_content(
            model=MODEL, contents=batch,
            config=types.EmbedContentConfig(task_type=task, output_dimensionality=DIMS)))
        out.extend(e.values for e in resp.embeddings)
        print(f"  embedded {min(i + BATCH, len(texts))}/{len(texts)}")
    v = np.asarray(out, dtype=np.float32)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def with_rate_limit(call, attempts: int = 8):
    """Retry a 429 after the delay the API asks for. The free tier allows 100
    embed requests a minute (each text counts), which a full index exceeds."""
    from google.genai import errors
    for attempt in range(attempts):
        try:
            return call()
        except errors.ClientError as e:
            if e.code != 429 or attempt == attempts - 1:
                raise
            m = re.search(r"retry in ([\d.]+)s", str(e))
            wait = float(m.group(1)) + 1 if m else 30.0
            print(f"  rate limited; waiting {wait:.0f}s")
            time.sleep(wait)


def _key(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def embed_cached(client: genai.Client, texts: list[str], task: str) -> np.ndarray:
    """embed(), reusing vectors already computed for the same text, model,
    dimensions and task. Entries for texts no longer in the corpus are kept:
    the cache is cheap and an edit may be reverted."""
    path = CACHE_DIR / f"{MODEL}-{DIMS}-{task}.npz"
    cache: dict[str, np.ndarray] = {}
    if path.exists():
        z = np.load(path)
        cache = dict(zip(z["keys"].tolist(), z["vecs"]))
    keys = [_key(t) for t in texts]
    todo = sorted({k: t for k, t in zip(keys, texts) if k not in cache}.items())
    print(f"  embedding cache: {len(texts) - sum(k not in cache for k in keys)}/{len(texts)} "
          f"chunks cached, {len(todo)} to embed ({path.name})")
    for i in range(0, len(todo), BATCH):      # save per batch: an interrupted run resumes
        part = todo[i:i + BATCH]
        cache.update(zip((k for k, _ in part), embed(client, [t for _, t in part], task)))
        CACHE_DIR.mkdir(exist_ok=True)
        np.savez_compressed(path, keys=np.array(list(cache)),
                            vecs=np.stack(list(cache.values())).astype(np.float32))
        print(f"  cached {min(i + BATCH, len(todo))}/{len(todo)}")
    return np.stack([cache[k] for k in keys])


def main() -> None:
    load_dotenv(ROOT / ".env")
    tracing.sync_env()          # CLI path never traces; see tracing.py
    records = conferences.load_all()          # every conference, one index
    if len({r["id"] for r in records}) != len(records):
        raise SystemExit("duplicate session ids across conferences")

    chunks = [c for r in records for c in render_chunks(r)]
    lens = sorted(len(c["text"]) for c in chunks)
    per_conf: dict[str, int] = {}
    for r in records:
        per_conf[r["conference_id"]] = per_conf.get(r["conference_id"], 0) + 1
    print("conferences:", per_conf)
    print(f"{len(records)} sessions -> {len(chunks)} chunks "
          f"(chars min={lens[0]} p50={lens[len(lens)//2]} max={lens[-1]})")
    by_type: dict[str, int] = {}
    for c in chunks:
        by_type[c["metadata"]["chunk_type"]] = by_type.get(c["metadata"]["chunk_type"], 0) + 1
    print("  by type:", by_type)

    CHUNKS_OUT.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in chunks))
    print(f"wrote {CHUNKS_OUT.name}")

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    vecs = embed_cached(client, [c["text"] for c in chunks], "RETRIEVAL_DOCUMENT")

    import chromadb
    chroma = chromadb.PersistentClient(path=str(CHROMA_DIR))
    if COLLECTION in [c.name for c in chroma.list_collections()]:
        chroma.delete_collection(COLLECTION)
    col = chroma.create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})
    col.add(ids=[c["id"] for c in chunks],
            embeddings=vecs.tolist(),
            documents=[c["text"] for c in chunks],
            metadatas=[c["metadata"] for c in chunks])
    print(f"indexed {col.count()} chunks into {CHROMA_DIR.name}/{COLLECTION}")


if __name__ == "__main__":
    main()
