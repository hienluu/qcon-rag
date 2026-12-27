#!/usr/bin/env python3
"""Read testers' feedback: from Firestore (deployed) or feedback/feedback.jsonl (local).

  .venv/bin/python feedback.py                 # local file
  .venv/bin/python feedback.py --firestore     # deployed app (uses your gcloud login)
  .venv/bin/python feedback.py --firestore --json > feedback-export.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import textwrap
from collections import Counter

from public import FEEDBACK_COLLECTION, FEEDBACK_FILE


def load(firestore: bool, project: str | None, database: str,
         collection: str = FEEDBACK_COLLECTION, file=FEEDBACK_FILE) -> list[dict]:
    if firestore:
        from google.auth.exceptions import DefaultCredentialsError
        from google.cloud import firestore as fs
        try:
            client = fs.Client(project=project, database=database)
        except DefaultCredentialsError:
            sys.exit("No Google credentials for Python. Run once: gcloud auth application-default login")
        return [d.to_dict() for d in client.collection(collection).stream()]
    if not file.exists():
        return []
    return [json.loads(line) for line in file.read_text().splitlines() if line.strip()]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--firestore", action="store_true", help="read the deployed app's Firestore")
    ap.add_argument("--project", help="GCP project (default: gcloud's)")
    ap.add_argument("--database", default=os.environ.get("FIRESTORE_DATABASE", "atlas-feedback"),
                    help="Firestore database (default: atlas-feedback, as deploy/config.sh creates)")
    ap.add_argument("--json", action="store_true", help="print raw records, one per line")
    a = ap.parse_args()
    latest = {}                                   # local file is append-only: last write per id wins
    for r in load(a.firestore, a.project, a.database):
        latest[r.get("id") or id(r)] = r
    rows = sorted(latest.values(), key=lambda r: r.get("at", ""))
    if a.json:
        for r in rows:
            print(json.dumps(r, ensure_ascii=False))
        return
    ratings = Counter(r.get("rating") for r in rows if r.get("kind") == "answer")
    print(f"{len(rows)} items · answers rated useful {ratings['up']}, not useful {ratings['down']} · "
          f"general comments {sum(r.get('kind') == 'general' for r in rows)}\n")
    for r in rows:
        mark = {"up": "+", "down": "-"}.get(r.get("rating"), " ")
        head = f"[{mark}] {r.get('at', '?')}  {r.get('kind')}"
        if r.get("q"):
            head += f"  “{r['q']}”  ({r.get('lens') or '-'}, {r.get('conference') or 'all'})"
        print(head)
        if r.get("answer", {}).get("takeaway"):
            print(textwrap.indent(textwrap.fill("answer: " + r["answer"]["takeaway"], 96), "    "))
        if r.get("comment"):
            print(textwrap.indent(textwrap.fill(r["comment"], 96), "    > "))
        if r.get("contact"):
            print(f"    contact: {r['contact']}")
        print()


if __name__ == "__main__":
    main()
