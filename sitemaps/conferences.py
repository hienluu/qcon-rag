"""Registry of crawled conferences — the one place that knows per-event paths.

Every conference lands in the same index; `conference_id` is the filter key that
keeps them apart. Session IDs are prefixed (`boston2026/...`, `sf2026/...`) so
slugs reused across events cannot collide.
"""
from __future__ import annotations

import json
import pathlib
import re

HERE = pathlib.Path(__file__).parent

CONFERENCES: dict[str, dict] = {
    "boston-2026": {
        "name": "QCon AI Boston",
        "year": 2026,
        "id_prefix": "boston2026",
        "url_file": "boston-ai-2026-sessions.txt",
        "html_dir": "boston-2026",
        "out": "boston-2026-sessions.jsonl",
    },
    "sf-2026": {
        "name": "QCon San Francisco",
        "year": 2026,
        "id_prefix": "sf2026",
        "url_file": "sf-2026-sessions.txt",
        "html_dir": "sf-2026",
        "out": "sf-2026-sessions.jsonl",
    },
    "nyc-2026": {
        "name": "QCon AI New York",
        "year": 2026,
        "id_prefix": "newyork2026",
        "url_file": "nyc-2026-sessions.txt",
        "html_dir": "nyc-2026",
        "out": "nyc-2026-sessions.jsonl",
    },
    "london-2026": {
        "name": "QCon London",
        "year": 2026,
        "id_prefix": "london2026",
        "url_file": "london-2026-sessions.txt",
        "html_dir": "london-2026",
        "out": "london-2026-sessions.jsonl",
    },
}

DEFAULT = "boston-2026"


def get(conf_id: str) -> dict:
    if conf_id not in CONFERENCES:
        raise SystemExit(f"unknown conference {conf_id!r}; known: {', '.join(CONFERENCES)}")
    return {"id": conf_id, **CONFERENCES[conf_id]}


_ALIASES = {"sf": "sf-2026", "san francisco": "sf-2026", "qcon sf": "sf-2026",
            "boston": "boston-2026",
            "nyc": "nyc-2026", "ny": "nyc-2026", "new york": "nyc-2026",
            "london": "london-2026", "qcon london": "london-2026"}
# "QCon AI" alone is deliberately not an alias: Boston and New York both match.


def resolve(value: str | None) -> str | None:
    """Map what a user or model types ("SF", "QCon San Francisco", "boston-2026")
    to a conference id. Empty -> None (all conferences). Unknown -> ValueError,
    never a silent "no filter", which would answer about the wrong event."""
    if not value or not value.strip():
        return None
    v = value.strip().lower()
    if v in CONFERENCES:
        return v
    for cid, c in CONFERENCES.items():
        if v in (c["id_prefix"], c["name"].lower(), f"{c['name'].lower()} {c['year']}"):
            return cid
    # whole words only ("ny" must not match "any"); two events -> ambiguous
    hits = {cid for alias, cid in _ALIASES.items()
            if re.search(rf"\b{re.escape(alias)}\b", v)}
    if len(hits) == 1:
        return hits.pop()
    raise ValueError(f"unknown conference {value!r}; use one of: "
                     + ", ".join(f"{k} ({c['name']})" for k, c in CONFERENCES.items()))


def speaker_lines(rec: dict) -> list[str]:
    """Speakers for a prompt: name, tagline and bio. Retrieval matches on bios, so
    a model that isn't shown them denies what was just found for it."""
    out = []
    for s in rec["speakers"]:
        if s.get("name"):
            out.append(s["name"] + (f" — {s['tagline']}" if s.get("tagline") else ""))
            if s.get("bio"):
                out.append(f"  Bio: {' '.join(s['bio'].split())}")
    return out or ["—"]


def session_files() -> list[pathlib.Path]:
    """Parsed JSONL for every conference that has been parsed."""
    return [p for c in CONFERENCES.values() if (p := HERE / c["out"]).exists()]


def load_all() -> list[dict]:
    """All parsed sessions across conferences, in registry order."""
    return [json.loads(line)
            for p in session_files()
            for line in p.read_text().splitlines() if line.strip()]
