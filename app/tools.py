"""Tools exposed to the router agent.

Six tools, two kinds of answer:

  search_sessions      semantic + lexical retrieval — for "what is this about"
  filter_sessions      exact metadata filter       — for "which/when/where"
  aggregate_sessions   exact counts and grouping   — for "how many/who has most"
  find_company_speakers  exact employer lookup     — for "anyone from OpenAI?"
  find_speakers_by_job_title, rank_companies       — for "any CTOs?", "which companies?"

The split is the whole point of the router. Counting and ordering are computed
in Python and are exact; only open-ended semantic questions go through top-k
retrieval, which by construction cannot see the whole corpus.

Each function's **docstring is the schema the model reads** — it is prompt, not
documentation. Errors are returned rather than raised so the model can recover
(retry with different arguments, or tell the user) instead of the run dying.
"""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import sessions as _sessions  # noqa: E402
from sitemaps import conferences as _conferences  # noqa: E402

_ENGINE = None
SNIPPET_CHARS = 1200


def _engine():
    """RagEngine is expensive (Chroma + BM25 + client). Build once, reuse."""
    global _ENGINE
    if _ENGINE is None:
        from engine import RagEngine
        _ENGINE = RagEngine()
    return _ENGINE


def search_sessions(query: str, k: int = 8, date: str = "", kind: str = "",
                    conference: str = "") -> dict:
    """Search conference sessions by meaning and keywords.

    Use for open-ended questions about session CONTENT — topics, themes,
    techniques, or what a talk covers. Do NOT use for counting, for "how many",
    or for listing everything on a day or in a room: use aggregate_sessions or
    filter_sessions instead, which are exact.

    Args:
        query: What to search for, in natural language.
        k: How many sessions to return. Default 8.
        date: Optional ISO date filter, e.g. "2026-06-01". Empty means any day.
        kind: Optional "presentation" or "keynote". Empty means any.
        conference: "london-2026", "boston-2026", "sf-2026" or "nyc-2026". Empty searches all.

    Returns:
        Ranked sessions with the matched text, plus which retriever found each
        one. If nothing relevant matches, the list is empty — say so rather
        than inventing an answer.
    """
    try:
        conf = _conferences.resolve(conference)      # raises on an unknown name
        iso = _sessions.require_date(date, conf)     # raises on a garbage date
        recs = {rec["id"]: rec for rec in _sessions.load()}
        r = _engine().retrieve(query, k=max(1, min(k, 20)),
                               date=iso, kind=kind or None, conference=conf)
        return {
            "query": query,
            "returned": len(r["selected"]),
            "sessions": [{
                "rank": s["rank"],
                "session_id": s["session_id"],
                "conference": s.get("conference_id"),
                "title": s["title"],
                "speakers": s["speakers"],
                "speaker_titles": _sessions.speaker_titles(recs.get(s["session_id"], {})),
                "date": s["date"],
                "start_time": s["start_time"],
                "location": s["location"],
                "kind": s["kind"],
                "topics": s["topics"],
                "url": s["url"],
                "matched_on": s["chunk_type"],
                "found_by": "+".join(x for x, on in
                                     (("semantic", s.get("dense_rank")),
                                      ("keyword", s.get("bm25_rank"))) if on),
                "text": (s["text"] or "")[:SNIPPET_CHARS],
            } for s in r["selected"]],
        }
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}", "sessions": []}


def filter_sessions(date: str = "", kind: str = "", location: str = "",
                    speaker: str = "", topic: str = "", sort: str = "time",
                    limit: int = 0, min_speakers: int = 0,
                    conference: str = "", track: str = "", text: str = "") -> dict:
    """List sessions matching exact metadata. Results are exact, not ranked.

    Use for "which sessions are on X", "what is in room Y", "what is the first
    session on Z", "what is <speaker> presenting". Prefer this over
    search_sessions whenever the question is about schedule, room, day, or a
    named speaker rather than subject matter.

    Args:
        date: ISO date like "2026-06-01". Also accepts "June 1" or a weekday
            (a weekday needs `conference` — events share weekdays).
        kind: "presentation" or "keynote".
        location: Room name or part of one, e.g. "Metcalf" or "Ballroom".
        speaker: Speaker name or part of one. Not a company: use find_company_speakers.
            Adds each talk's abstract and the speaker's bio, if published.
        topic: Topic or title keyword.
        sort: "time" (default), "title", or "location".
        limit: Max sessions to return; 0 means all.
        min_speakers: Only sessions with at least this many speakers. Use
            min_speakers=2 for "which sessions have more than one speaker".
            This is NOT the same as aggregate_sessions(group_by="speaker",
            min_count=2), which finds speakers giving more than one talk.
        conference: "london-2026", "boston-2026", "sf-2026" or "nyc-2026". Empty means all.
        track: Track name or part of one, e.g. "Staff+". London and SF have tracks.
        text: Word or phrase in the title, topics or abstract, e.g. "Kubernetes".
            Use for "which talks mention X". Formats are in the title: use
            topic="panel", "unconference" or "workshop" for those.

    Returns:
        {"total": N, "returned": M, "sessions": [...]}. `total` is the count
        BEFORE any limit — report `total` when asked how many, never `returned`.
        by_conference: that total split by event, when no conference was given. So
            one call covers all events; don't repeat it per conference.
        did_you_mean: speakers with a similar name, when `speaker` matched nobody.
    """
    try:
        return _sessions.filter_sessions(
            date=date or None, kind=kind or None, location=location or None,
            speaker=speaker or None, topic=topic or None,
            sort=sort or "time", limit=limit or None,
            min_speakers=min_speakers,
            conference=conference or None, track=track or None, text=text or None)
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}", "total": 0, "sessions": []}


def aggregate_sessions(group_by: str = "", date: str = "", kind: str = "",
                       location: str = "", speaker: str = "", topic: str = "",
                       min_count: int = 1, min_speakers: int = 0,
                       conference: str = "", track: str = "", text: str = "",
                       min_conferences: int = 1) -> dict:
    """Count sessions exactly, optionally grouped. Always use this for "how many".

    Never estimate a count from search results — this is the only correct way to
    answer a counting question.

    Args:
        group_by: "" for a plain total, or one of "conference", "date",
            "day_of_week", "kind", "location", "track", "speaker", "topic", "title".
        date: Optional ISO date filter, e.g. "2026-06-01".
        kind: Optional "presentation" or "keynote".
        location: Optional room filter.
        speaker: Optional speaker filter.
        topic: Optional topic filter.
        min_count: Only return groups with at least this many sessions. Use
            min_count=2 with group_by="speaker" to find speakers giving more
            than one talk. (For sessions that HAVE several speakers, use
            filter_sessions(min_speakers=2) instead — a different question.)
        min_speakers: Only count sessions having at least this many speakers.
        conference: "london-2026", "boston-2026", "sf-2026" or "nyc-2026". Empty counts ALL — use
            group_by="conference" for a per-event breakdown.
        track: Optional track filter (London and SF).
        text: Only sessions with this word or phrase in the title, topics or
            abstract. Use for "how many talks mention X".
        min_conferences: Only groups found at this many conferences. With
            group_by="speaker", min_conferences=2: people who spoke at more than
            one event. With group_by="title", min_conferences=2: talks repeated.

    Returns:
        {"total": N} plus, when grouped, {"groups": [{"key", "count",
        "conferences", "sessions"}], "ungrouped": U}. `ungrouped` counts sessions that have no
        value for the grouped field (many sessions list no topics, and
        unconference/sponsored slots list no speaker) — they are excluded from groups, not bucketed under a
        placeholder.
    """
    try:
        return _sessions.aggregate_sessions(
            group_by=group_by or None, date=date or None, kind=kind or None,
            location=location or None, speaker=speaker or None,
            topic=topic or None, min_count=min_count, min_speakers=min_speakers,
            conference=conference or None, track=track or None,
            text=text or None, min_conferences=min_conferences)
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}", "total": 0}


def find_company_speakers(company: str, conference: str = "") -> dict:
    """Find every speaker from a company. Checks every speaker's job title, so it is exact.

    Always use this, never search_sessions, for "any speakers from OpenAI?",
    "who works at Netflix?", "how many speakers are from Google?" or "is
    <company> speaking?".

    Args:
        company: Company name, e.g. "OpenAI". Correct obvious typos first.
        conference: "london-2026", "boston-2026", "sf-2026" or "nyc-2026". Empty checks all four.

    Returns:
        total: number of people whose title says they work there now.
        speakers: those people, each with title and sessions (a person may give
            several). List all of them.
        title_mentions: people whose title names the company in some other way.
            Read the title before saying they work there.
        former: people who used to work there. Leave them out of the answer,
            without comment, unless the user asked about former employees.
        did_you_mean: similar company names that were NOT included above. If one
            is clearly what the user meant, call again with it.
    """
    try:
        return _sessions.speakers_by_company(company, conference or None)
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}", "total": 0, "speakers": []}


def find_speakers_by_job_title(job_title: str, conference: str = "") -> dict:
    """Find every speaker with a job title now, such as "CTO", "founder", "VP" or
    "principal engineer". Checks every speaker, so it is exact.

    Args:
        job_title: The role, singular. "CTO" also finds "Chief Technology Officer".
        conference: "london-2026", "boston-2026", "sf-2026" or "nyc-2026". Empty checks all four.

    Returns:
        total: number of people. speakers: each with title and sessions.
    """
    try:
        return _sessions.speakers_by_job_title(job_title, conference or None)
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}", "total": 0, "speakers": []}


def rank_companies(conference: str = "") -> dict:
    """List the companies speakers work for, with how many speakers each has, most
    first. Exact. Use for "which companies have the most speakers?" and "what
    companies are at QCon SF?".

    Args:
        conference: "london-2026", "boston-2026", "sf-2026" or "nyc-2026". Empty covers all four.

    Returns:
        total: number of companies. companies: [{company, speakers, conferences,
        at_several, names}]. at_several people spoke at more than one conference, so
        conferences can add up to more than speakers. names: the largest 15 only.
    """
    try:
        return _sessions.rank_companies(conference or None)
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}", "total": 0, "companies": []}


TOOLS = [search_sessions, filter_sessions, aggregate_sessions, find_company_speakers,
         find_speakers_by_job_title, rank_companies]
