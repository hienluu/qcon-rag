#!/usr/bin/env python3
"""Exact structured queries over the session data — no embeddings, no model.

This is the deterministic half of the router: counting, ordering, filtering and
enumeration are `len()` and `sorted()`, not retrieval. Measured motivation —
"how many talks are on June 1?" returns 3 via top-k RAG and 18 via full-context,
against a true 26. Both are wrong; this module cannot be.

Everything here is pure Python over the parsed JSONL, so results are exact by
construction and cost nothing.
"""
from __future__ import annotations

import collections
import re

from sitemaps import conferences

# Summary fields returned to callers. The abstract is deliberately excluded —
# structured queries answer "which/when/how many", and full abstracts would
# swamp a tool result that may contain dozens of rows.
SUMMARY_FIELDS = ("id", "conference_id", "title", "kind", "track", "date",
                  "day_of_week", "start_time", "duration_minutes", "location", "url")

_CACHE: list[dict] | None = None

_MONTHS = {m.lower(): i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June",
     "July", "August", "September", "October", "November", "December"], 1)}


def load() -> list[dict]:
    """Parsed sessions for every conference, loaded once and cached."""
    global _CACHE
    if _CACHE is None:
        _CACHE = conferences.load_all()
    return _CACHE


def _in_conf(rec: dict, conference: str | None) -> bool:
    return not conference or rec.get("conference_id") == conference


def normalize_date(value: str | None, conference: str | None = None) -> str | None:
    """Accept '2026-06-01', 'June 1', 'jun 1', 'monday' → ISO date, else None.

    The model is told to pass ISO dates, but it will occasionally pass what the
    user typed. Normalizing here is cheaper than a wrong answer.

    A weekday is ambiguous across conferences (Monday is Jun 1 in Boston and
    Nov 16 in SF). Without a conference to narrow it, that raises rather than
    picking the first match — which would silently answer about the wrong event.
    """
    if not value:
        return None
    v = value.strip().lower()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
        return v
    if m := re.match(r"([a-z]+)\.?\s+(\d{1,2})", v):        # "june 1", "jun 1"
        mon = next((n for name, n in _MONTHS.items() if name.startswith(m[1])), None)
        if mon:
            years = {r.get("year") for r in load() if _in_conf(r, conference)} or {2026}
            return f"{min(y for y in years if y)}-{mon:02d}-{int(m[2]):02d}"
    by_dow = sorted({(r["date"], r.get("conference_id")) for r in load()
                     if r.get("date") and _in_conf(r, conference)
                     and (r.get("day_of_week") or "").lower() == v})
    if len({d for d, _ in by_dow}) > 1:
        raise ValueError(
            f"{value!r} is ambiguous: "
            + ", ".join(f"{d} ({c})" for d, c in by_dow)
            + "; pass an ISO date or a conference")
    return by_dow[0][0] if by_dow else None


def require_date(value: str | None, conference: str | None = None) -> str | None:
    """Normalize a date, or raise if it was supplied and cannot be parsed.

    Silently dropping an unparseable filter is the dangerous failure: the caller
    asked to narrow to one day and would instead get the whole corpus back,
    reported as if it were that day's count.
    """
    if not value:
        return None
    iso = normalize_date(value, conference)
    if iso is None:
        known = sorted({r["date"] for r in load()
                        if r.get("date") and _in_conf(r, conference)})
        raise ValueError(
            f"unrecognized date {value!r}; use ISO format like {known[0]!r} "
            f"(program dates: {', '.join(known)})")
    return iso


def _speakers(rec: dict) -> list[str]:
    return [s["name"] for s in rec.get("speakers") or [] if s.get("name")]


def _matches(rec: dict, date, kind, location, speaker, topic, min_speakers=0,
             conference=None, track=None) -> bool:
    if not _in_conf(rec, conference):
        return False
    if track and track.lower() not in (rec.get("track") or "").lower():
        return False
    if date and rec.get("date") != date:
        return False
    if kind and (rec.get("kind") or "").lower() != kind.lower():
        return False
    if location and location.lower() not in (rec.get("location") or "").lower():
        return False
    if speaker and not any(speaker.lower() in n.lower() for n in _speakers(rec)):
        return False
    if topic:
        hay = " ".join(rec.get("topics") or []) + " " + (rec.get("title") or "")
        if topic.lower() not in hay.lower():
            return False
    # "sessions with >1 speaker" is a different question from "speakers with >1
    # session" (which is group_by='speaker' + min_count). Without this the agent
    # cannot express it at all, and will improvise a confident wrong answer.
    if min_speakers and len(_speakers(rec)) < min_speakers:
        return False
    return True


def summarize(rec: dict) -> dict:
    out = {f: rec.get(f) for f in SUMMARY_FIELDS}
    out["speakers"] = _speakers(rec)
    out["topics"] = rec.get("topics") or []
    return out


# --------------------------------------------------------------------------
def filter_sessions(date: str | None = None, kind: str | None = None,
                    location: str | None = None, speaker: str | None = None,
                    topic: str | None = None, sort: str | None = None,
                    limit: int | None = None, min_speakers: int = 0,
                    conference: str | None = None, track: str | None = None) -> dict:
    """Exact metadata filter. Returns {'total', 'returned', 'sessions'}.

    `total` is the count *before* `limit`, so a truncated result never reads as
    a complete one — the difference between "3 sessions" and "3 of 26".
    """
    conference = conferences.resolve(conference)
    date = require_date(date, conference)
    rows = [r for r in load()
            if _matches(r, date, kind, location, speaker, topic, min_speakers,
                        conference, track)]

    keys = {"time": lambda r: (r.get("date") or "", r.get("start_time") or ""),
            "start_time": lambda r: (r.get("date") or "", r.get("start_time") or ""),
            "date": lambda r: (r.get("date") or "", r.get("start_time") or ""),
            "title": lambda r: (r.get("title") or "").lower(),
            "location": lambda r: (r.get("location") or "")}
    rows.sort(key=keys.get(sort or "time", keys["time"]))

    total = len(rows)
    if limit:
        rows = rows[:limit]
    return {"total": total, "returned": len(rows),
            "sessions": [summarize(r) for r in rows]}


def aggregate_sessions(group_by: str | None = None, date: str | None = None,
                       kind: str | None = None, location: str | None = None,
                       speaker: str | None = None, topic: str | None = None,
                       min_count: int = 1, min_speakers: int = 0,
                       conference: str | None = None, track: str | None = None) -> dict:
    """Exact counts, optionally grouped.

    group_by: conference | date | day_of_week | kind | location | track |
              speaker | topic | None
    min_count: only return groups with at least this many sessions — this is
    what answers "which speaker gives more than one talk?" in a single call.
    """
    conference = conferences.resolve(conference)
    date = require_date(date, conference)
    rows = [r for r in load()
            if _matches(r, date, kind, location, speaker, topic, min_speakers,
                        conference, track)]
    if group_by == "conference":
        group_by = "conference_id"

    if not group_by:
        return {"total": len(rows), "group_by": None, "groups": None}

    counts: collections.Counter[str] = collections.Counter()
    members: dict[str, list[str]] = collections.defaultdict(list)
    ungrouped = 0
    for r in rows:
        if group_by in ("speaker", "topic"):
            # Multi-valued and often absent (2 sessions have no speaker, 18 have
            # no topics). A placeholder bucket would be counted as if it were a
            # real speaker/topic — "which speaker has 2 talks?" would return the
            # unconference placeholder alongside the true answer. Skip instead,
            # and report how many were skipped rather than hiding it.
            keys = _speakers(r) if group_by == "speaker" else (r.get("topics") or [])
            if not keys:
                ungrouped += 1
                continue
        else:
            keys = [str(r.get(group_by) or "(none)")]
        for kk in keys:
            counts[kk] += 1
            members[kk].append(r.get("title") or r.get("slug"))

    groups = [{"key": k, "count": n, "sessions": members[k]}
              for k, n in counts.most_common() if n >= min_count]
    return {"total": len(rows), "group_by": group_by, "groups": groups,
            "n_groups": len(groups), "ungrouped": ungrouped}


# --------------------------------------------------------------------------
if __name__ == "__main__":
    # Self-check against facts verified by hand against the corpus.
    B = "boston-2026"
    checks = [
        ("sessions on 2026-06-01", filter_sessions(date="2026-06-01")["total"], 26),
        ("sessions on 2026-06-02", filter_sessions(date="2026-06-02")["total"], 26),
        ("'June 1' normalizes", filter_sessions(date="June 1")["total"], 26),
        ("boston total", aggregate_sessions(conference=B)["total"], 52),
        ("'Boston' alias resolves", aggregate_sessions(conference="Boston")["total"], 52),
        ("boston keynotes", aggregate_sessions(kind="keynote", conference=B)["total"], 3),
        ("boston busiest room",
         aggregate_sessions(group_by="location", conference=B)["groups"][0]["count"], 13),
        ("boston speakers >1 talk",
         len(aggregate_sessions(group_by="speaker", min_count=2, conference=B)["groups"]), 1),
        ("boston sessions >1 speaker",
         filter_sessions(min_speakers=2, conference=B)["total"], 3),
        ("boston monday unambiguous",
         filter_sessions(date="monday", conference=B)["total"], 26),
    ]
    S = "sf-2026"
    checks += [
        ("sf total", aggregate_sessions(conference=S)["total"], 100),
        ("'SF' alias resolves", aggregate_sessions(conference="SF")["total"], 100),
        ("sf keynotes", aggregate_sessions(kind="keynote", conference=S)["total"], 4),
        ("sf Nov 16 (ISO)", filter_sessions(date="2026-11-16")["total"], 37),
        ("sf 'Nov 17' normalizes", filter_sessions(date="Nov 17")["total"], 37),
        ("sf tuesday", filter_sessions(date="tuesday", conference=S)["total"], 37),
        ("sf track filter", filter_sessions(track="Staff+", conference=S)["total"], 6),
        ("nyc total", aggregate_sessions(conference="NYC")["total"], 37),
        ("nyc keynotes", aggregate_sessions(kind="keynote", conference="nyc-2026")["total"], 2),
        ("nyc 'Dec 15' normalizes", filter_sessions(date="Dec 15")["total"], 20),
        ("london total", aggregate_sessions(conference="London")["total"], 102),
        ("london keynotes", aggregate_sessions(kind="keynote", conference="london-2026")["total"], 4),
        ("london 'Mar 17' normalizes", filter_sessions(date="Mar 17")["total"], 38),
        ("london monday", filter_sessions(date="monday", conference="london-2026")["total"], 35),
        ("all conferences", aggregate_sessions()["total"], 291),
    ]
    try:
        filter_sessions(date="monday")
        checks.append(("unscoped 'monday' raises", "no error", "ValueError"))
    except ValueError:
        checks.append(("unscoped 'monday' raises", "ValueError", "ValueError"))
    ok = True
    for label, got, want in checks:
        flag = "ok " if got == want else "FAIL"
        ok &= got == want
        print(f"  [{flag}] {label:<28} got={got} want={want}")

    by_conf = aggregate_sessions(group_by="conference")["groups"]
    print("\n  per conference: " + ", ".join(f"{g['key']}={g['count']}" for g in by_conf))
    first = filter_sessions(date="2026-06-02", sort="time", limit=1)["sessions"][0]
    print(f"\n  first session Jun 2: {first['title'][:46]} "
          f"({first['start_time']}, {', '.join(first['speakers'])})")
    dup = aggregate_sessions(group_by="speaker", min_count=2, conference=B)["groups"]
    print(f"  speaker with 2 talks: {dup[0]['key']} -> {dup[0]['sessions']}")
    print("\n", "all checks passed" if ok else "CHECKS FAILED")
