#!/usr/bin/env python3
"""How close is the nearest talk to a question? One embedding per question, no other model.

  .venv/bin/python eval_nearest.py

nearest_evalset.jsonl has three groups: questions talks answer ("covered"), engineering
questions the programs may not cover ("engineering"), and the rest ("off-topic"). A cutoff
for showing "Nearest talks" has to sit between the last group and the other two."""
from __future__ import annotations

import json
import pathlib
from concurrent.futures import ThreadPoolExecutor

import embeddings
import sessions
from engine import RagEngine

ROWS = [json.loads(x) for x in (pathlib.Path(__file__).parent / "nearest_evalset.jsonl").read_text().splitlines()]


def nearest(engine: RagEngine, row: dict, k: int = 3) -> list[tuple[float, str]]:
    """The k closest talks as (cosine similarity, title), best chunk per talk, without empty slots."""
    where = {"conference_id": row["conference"]} if row["conference"] else None
    vec = [float(x) for x in embeddings.CURRENT.embed_query(row["question"])]
    r = engine.col.query(query_embeddings=[vec], n_results=80, where=where, include=["distances", "metadatas"])
    out: dict[str, tuple[float, str]] = {}
    for d, m in zip(r["distances"][0], r["metadatas"][0]):
        s = engine.sessions[m["session_id"]]
        if not sessions.is_slot(s):
            out.setdefault(m["session_id"], (1 - d, s["title"]))
    return list(out.values())[:k]


def main() -> None:
    engine = RagEngine()
    with ThreadPoolExecutor(6) as p:
        got = list(zip(ROWS, p.map(lambda r: nearest(engine, r), ROWS)))
    for g in ("covered", "engineering", "off-topic"):
        rows = sorted((x for x in got if x[0]["group"] == g), key=lambda x: -x[1][0][0])
        print(f"\n{g}: {rows[-1][1][0][0]:.2f} to {rows[0][1][0][0]:.2f}")
        for r, near in rows:
            print(f"  {near[0][0]:.3f}  {r['question']}")
            print("         " + " | ".join(f"{t[:48]} ({s:.2f})" for s, t in near))
    # what each cutoff would do
    top = {g: [n[0][0] for r, n in got if r["group"] == g] for g in ("covered", "engineering", "off-topic")}
    print("\ncutoff   list hidden for: covered  engineering  off-topic")
    for c in (x / 100 for x in range(34, 62, 2)):
        print(f"  {c:.2f}" + "".join(f"{sum(s < c for s in v):>12}/{len(v)}" for v in top.values()))


if __name__ == "__main__":
    main()
