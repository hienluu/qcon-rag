"""The front page's suggested questions, and their answers prepared in advance.

    make starters                                  # answer them all again, then read what it prints
    .venv/bin/python starters.py "more than one"   # only the questions containing this

Questions: insights/starters.json, edited by hand. Answers:
insights/starter_answers.json, written here and served before any model is
called, so the most-clicked questions open at once and say what was reviewed.
Answers are stamped with the program data and themes they came from; after
either changes the server ignores them until this is run again."""
from __future__ import annotations

import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).parent
QUESTIONS = ROOT / "insights" / "starters.json"
ANSWERS = ROOT / "insights" / "starter_answers.json"
LENSES = ("staff", "architect", "director")


def groups() -> list[dict]:
    return json.loads(QUESTIONS.read_text())["groups"]


def wanted() -> list[tuple[str, str]]:
    """Every (question, lens) the front page can offer."""
    out = []
    for g in groups():
        for lens in LENSES:
            qs = g["questions"]
            out += [(q, lens) for q in (qs[lens] if isinstance(qs, dict) else qs)]
    return list(dict.fromkeys(out))


def stamp() -> str:
    """Changes when a session, or the theme a talk belongs to, changes."""
    h = hashlib.sha256()
    for f in sorted((ROOT / "sitemaps").glob("*-sessions.jsonl")):
        h.update(f.read_bytes())
    themes = json.loads((ROOT / "insights" / "insights.json").read_text())
    h.update(json.dumps({k: v.get("theme") for k, v in sorted(themes["sessions"].items())}).encode())
    return h.hexdigest()[:16]


def load() -> list[tuple[str, str, dict]]:
    """(question, lens, answer event) for each prepared answer that is still current."""
    if not ANSWERS.exists():
        return []
    d = json.loads(ANSWERS.read_text())
    if d["stamp"] != stamp():
        print("[starters] the program data or themes changed: run `make starters`", flush=True)
        return []
    offered = set(wanted())
    return [(a["q"], a["lens"], a["answer"]) for a in d["answers"] if (a["q"], a["lens"]) in offered]


def main(only: str = "") -> None:
    from concurrent.futures import ThreadPoolExecutor

    import ask
    from engine import RagEngine
    asker = ask.Asker(RagEngine())
    # a lookup's answer does not depend on the lens: ask once
    jobs = list(dict.fromkeys((q, "architect" if ask.route(q) == "lookup" else lens) for q, lens in wanted()))
    kept = {(q, lens): a for q, lens, a in load()} if only else {}
    jobs = [j for j in jobs if only.lower() in j[0].lower() or j not in kept]
    with ThreadPoolExecutor(4) as p:
        got = dict(zip(jobs, p.map(lambda j: list(asker.ask(j[0], None, j[1]))[-1], jobs)))
    for a in got.values():
        a.pop("routed_by", None)                   # how this run was routed, not part of the answer
    bad = [j for j, a in got.items() if a["type"] != "answer" or a.get("covered") is False
           or not (a.get("text") or a.get("approaches"))]
    if bad:
        raise SystemExit(f"no usable answer, nothing written: {bad}")
    rows = [{"q": q, "lens": lens, "answer": {**(got.get((q, lens)) or got.get((q, "architect")) or kept[(q, lens)]), "prepared": True}}
            for q, lens in wanted()]
    ANSWERS.write_text(json.dumps({"stamp": stamp(), "answers": rows}, indent=1, ensure_ascii=False) + "\n")
    for (q, lens), a in got.items():
        print(f"\n## {q}  [{lens}]\n{a.get('takeaway') or a['text']}")
        for x in a.get("approaches", []):
            print(f"  - {x['name']}: {x['summary']}  ({len(x['sessions'])} talks)")
    print(f"\nwrote {len(rows)} answers to {ANSWERS.relative_to(ROOT)}. Read them before committing.")


if __name__ == "__main__":
    import sys
    main(" ".join(sys.argv[1:]))
