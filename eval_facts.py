#!/usr/bin/env python3
"""Ask the running app questions about the program itself and check the facts.

Counts, companies, job titles, tracks, repeats and names have one right answer,
so each row of facts_evalset.jsonl lists text the answer must contain ("a|b"
means either). No judge. Needs `make serve`; costs one model answer per row.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).parent


def ask(url: str, row: dict) -> dict:
    p = {"q": row["question"], "lens": "architect", "fresh": "1"}
    if row.get("conference"):
        p["conference"] = row["conference"]
    last: dict = {}
    with urllib.request.urlopen(f"{url}/api/ask?{urllib.parse.urlencode(p)}", timeout=90) as r:
        for line in r:
            if line.startswith(b"data:"):
                last = json.loads(line[5:])
    return last


def check(row: dict, ans: dict) -> list[str]:
    """What the answer should have said and didn't."""
    flat = lambda s: s.lower().replace("\u2019", "'")
    text = flat(ans.get("text") or ans.get("takeaway") or ans.get("detail") or "")
    return [m for m in row["must_include"] if not any(flat(o) in text for o in m.split("|"))]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--url", default="http://127.0.0.1:8100")
    ap.add_argument("--workers", type=int, default=6, help="the Momento account allows 16 requests at once")
    ap.add_argument("-v", action="store_true", help="print every answer")
    a = ap.parse_args()
    rows = [json.loads(x) for x in (ROOT / "facts_evalset.jsonl").read_text().splitlines()]

    def run(row):
        t = time.perf_counter()
        try:
            ans = ask(a.url, row)
        except Exception as e:  # noqa: BLE001 - report it as this row's failure
            ans = {"kind": "error", "detail": f"{type(e).__name__}: {e}"}
        return ans, time.perf_counter() - t

    bad = 0
    with ThreadPoolExecutor(a.workers) as pool:
        for row, (ans, dt) in zip(rows, pool.map(run, rows)):
            miss = check(row, ans)
            bad += bool(miss)
            tools = ", ".join(t["name"] for t in ans.get("tool_calls") or [])
            print(f"{'FAIL' if miss else 'ok  '} {dt:5.1f}s  {row['question']}  [{ans.get('kind') or ans.get('type')}: {tools}]"
                  + (f"  missing {miss}" if miss else ""))
            if a.v or miss:
                print("      " + (ans.get("text") or ans.get("takeaway") or ans.get("detail") or "")[:900].replace("\n", "\n      "))
    print(f"\n{len(rows) - bad}/{len(rows)} correct")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
