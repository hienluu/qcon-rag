#!/usr/bin/env python3
"""Lookup or topic? Compare the rules in ask.py with Momento's decision models.

    .venv/bin/python eval_router.py

Scores the instructions in router.py on router_evalset.jsonl: 90 questions,
labelled before any model saw them, many awkward on purpose. The existing eval
questions are scored too, but the rules were written against those. The
instructions were chosen over a shorter version on these same 90, so add new
questions before tuning them again."""
from __future__ import annotations

import json
import pathlib
import statistics
import time
from concurrent.futures import ThreadPoolExecutor

import ask
import router

ROOT = pathlib.Path(__file__).parent
MODELS = ["momento/decider-2b", "momento/elephant-1", "momento/mammoth-1"]


def decide(model: str, q: str) -> tuple[float, float]:
    """(probability of lookup, seconds)"""
    for attempt in range(3):
        t = time.perf_counter()
        try:
            return router.p_lookup(q, model, timeout=40), time.perf_counter() - t
        except Exception:                # noqa: BLE001
            if attempt == 2:
                raise
            time.sleep(1 + attempt)


def run(model, rows):
    with ThreadPoolExecutor(4) as p:
        return list(p.map(lambda r: decide(model, r["question"]), rows))


def score(rows, routes) -> tuple[int, list[str]]:
    bad = [f"{r['question']}  (said {g})" for r, g in zip(rows, routes) if g != r["route"]]
    return len(rows) - len(bad), bad


def main() -> None:
    read = lambda f: [json.loads(x) for x in (ROOT / f).read_text().splitlines()]
    dev = [{"question": r["question"], "route": k} for f, k in (("facts_evalset.jsonl", "lookup"), ("atlas_evalset.jsonl", "topic"))
           for r in read(f)]
    test = read("router_evalset.jsonl")
    rules = lambda rows: ["topic" if ask.route(r["question"]) == "landscape" else "lookup" for r in rows]
    name = lambda p: "lookup" if p >= 0.5 else "topic"
    base = rules(test)
    out = {}
    print(f"existing questions ({len(dev)}): rules {score(dev, rules(dev))[0]}")
    for m in MODELS:
        decide(m, "hello")                                # wake it, so timings are of a running model
        out[m] = run(m, test)
        print(f"  {m}: {score(dev, [name(x) for x, _ in run(m, dev)])[0]}")
    print(f"\ntest set ({len(test)}):")
    for label, routes, ts in [("rules", base, None)] + [(m, [name(x) for x, _ in r], [t for _, t in r]) for m, r in out.items()]:
        n, bad = score(test, routes)
        by = {k: sum(r["route"] == k == g for r, g in zip(test, routes)) for k in ("lookup", "topic")}
        t = "" if not ts else f" | median {statistics.median(ts) * 1000:.0f} ms, slowest of 20: {sorted(ts)[int(len(ts) * .95)] * 1000:.0f} ms"
        print(f"\n{label}: {n}/{len(test)} ({100 * n / len(test):.0f}%), lookup {by['lookup']}/45, topic {by['topic']}/45{t}")
        for b in bad:
            print("   ✗", b)


if __name__ == "__main__":
    main()
