#!/usr/bin/env python3
"""What visitors ask the Atlas, and what the talks don't cover.

  .venv/bin/python questions.py                 # local file
  .venv/bin/python questions.py --firestore     # deployed app (uses your gcloud login)
  .venv/bin/python questions.py --firestore --days 7
  .venv/bin/python questions.py --firestore --json > questions-export.jsonl

One record per answered question (public.question_record). Refused questions,
"For my work" text, and answers a visitor left before they finished aren't in it."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import statistics
from collections import Counter

import feedback
from public import QUESTIONS_COLLECTION, QUESTIONS_FILE

SOURCE = {"typed": "typed", "starter": "ready-made", "suggested": "For my work", "followup": "follow-up", "link": "link or recent"}


def clean(s: str) -> str:
    """Visitors' text on one line, without control characters a terminal would obey."""
    return " ".join("".join(c if c.isprintable() else " " for c in s or "").split())


def _same(q: str) -> str:
    return clean(q).lower().rstrip("?!. ")


def report(rows: list[dict], top: int = 15) -> str:
    if not rows:
        return "No questions recorded yet."
    n, out = len(rows), []

    def share(title, values):
        c = Counter(values)
        out.append(f"{title:<12}" + " · ".join(f"{k} {v} ({100 * v / n:.0f}%)" for k, v in c.most_common()))

    def listing(title, some):
        groups: dict[str, list[dict]] = {}
        for r in some:
            groups.setdefault(_same(r["q"]), []).append(r)
        ranked = sorted(groups.values(), key=lambda g: -len(g))
        out.append(f"\n{title} ({len(ranked)} different)")
        out.extend(f"  {len(g):>4}×  {clean(g[0]['q'])}" for g in ranked[:top])
        if len(ranked) > top:
            out.append(f"         … {len(ranked) - top} more (--top)")

    days = sorted(r["at"][:10] for r in rows)
    out.append(f"{n} questions, {len({_same(r['q']) for r in rows})} different, {days[0]} to {days[-1]}\n")
    share("Asked by", (SOURCE.get(r.get("src"), "other") for r in rows))
    share("Role", (r.get("lens") or "?" for r in rows))
    share("Conference", (r.get("conference") or "all" for r in rows))
    share("Answered as", ({"landscape": "topic", "lookup": "lookup"}.get(r.get("kind"), "failed") for r in rows))
    share("Answer", ("saved" if r.get("from_cache") else "new" for r in rows))
    if t := [r["latency_s"] for r in rows if r.get("latency_s")]:
        out.append(f"{'New answers':<12}{statistics.median(t):.1f}s typical, {max(t):.1f}s slowest")
    if rules := sum(r.get("routed_by") == "rules" for r in rows):
        out.append(f"{'Routing':<12}the rules decided {rules}")
    if gaps := [r for r in rows if r.get("covered") is False]:
        listing("NOT COVERED by the talks", gaps)
    if bad := [r for r in rows if r.get("outcome") in ("error", "timeout")]:
        listing("FAILED or too slow", bad)
    if back := [r for r in rows if r.get("fallback")]:
        listing("Sent to topic search, answered from program facts", back)
    own = [r for r in rows if r.get("src") != "starter"]
    listing("MOST ASKED, ready-made questions left out", own)
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--firestore", action="store_true", help="read the deployed app's Firestore")
    ap.add_argument("--project", help="GCP project (default: gcloud's)")
    ap.add_argument("--database", default=os.environ.get("FIRESTORE_DATABASE", "atlas-feedback"))
    ap.add_argument("--days", type=int, help="only the last N days")
    ap.add_argument("--top", type=int, default=15, help="questions shown per list")
    ap.add_argument("--json", action="store_true", help="print raw records, one per line")
    a = ap.parse_args()
    rows = sorted(feedback.load(a.firestore, a.project, a.database, QUESTIONS_COLLECTION, QUESTIONS_FILE),
                  key=lambda r: r["at"])
    if a.days:
        since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=a.days)).isoformat()
        rows = [r for r in rows if r["at"] >= since]
    print("\n".join(json.dumps(r, ensure_ascii=False, default=str) for r in rows) if a.json else report(rows, a.top))


if __name__ == "__main__":
    main()
