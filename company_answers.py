"""Answers to company questions, written straight from the program data.

"Which companies have the most speakers?" and "Any speakers from X?" need no
model, and must not use one: an endpoint can alter company names (Baseten came
back as another company), both in the answer and in the lookup it asks for.
Anything this can't read with certainty returns None and goes to the agent."""
from __future__ import annotations

import re

import sessions
from sitemaps import conferences

CONF = {"london-2026": r"london|ldn", "boston-2026": r"boston", "sf-2026": r"san francisco|sf",
        "nyc-2026": r"new york( city)?|nyc|ny"}
LABEL = {"london-2026": "QCon London", "boston-2026": "QCon AI Boston",
         "sf-2026": "QCon San Francisco", "nyc-2026": "QCon AI New York"}
_WHERE = re.compile(r"\s*\b(at|in|for|from)\s+(the\s+)?(qcon\s+)?(ai\s+)?(%s)(\s+(20)?26)?\b" % "|".join(CONF.values()), re.I)
_RANK = re.compile(r"^(which|what|list|show me|top|how many|rank|name)\b.*\b(compan(y|ies)|organi[sz]ations?|employers?)\b", re.I)
_RANK_VERB = re.compile(r"\b(most|top|biggest|largest|represented|speakers?|speaking|presenting|attending|sent|there|all)\b", re.I)
_TOPIC = re.compile(r"\b(about|on|using|use|building|build|covering|discuss\w*|talk(ing)? about|adopt\w*|mention\w*)\b", re.I)
_FROM = [re.compile(p, re.I) for p in (
    r"^(?:(?:are|is|were|was)\s+there\s+)?(?:any|which|what|who|list|show me|how many|the|all)?\s*(?:the\s+|all\s+|are\s+(?:the\s+)?)?"
    r"(?:speakers?|people|folks|engineers?|talks?|sessions?|presenters?|anyone|anybody|someone|somebody)"
    r"(?:\s+(?:is|are|were|was|do we have|come|comes|here))?\s+(?:from|by|at)\s+(?P<x>.+)$",
    r"^what\s+(?:are|did|do|is)\s+(?:the\s+)?(?:people|speakers|folks|engineers|anyone)\s+(?:from|at)\s+(?P<x>.+)$",
    r"^(?:is|are|was|were)\s+(?:anyone|anybody|someone|any\s+speakers?|there\s+anyone)\s+(?:here\s+)?from\s+(?P<x>.+)$",
    r"^who(?:\s+is|\s+are|['’]s)?\s+(?:here\s+)?(?:from|works?\s+(?:at|for)|speaking\s+from)\s+(?P<x>.+)$",
    r"^(?:does|did|do)\s+(?P<x>.+?)\s+(?:have|has|send|bring)\s+(?:any\s+|a\s+)?speakers?$",
)]
# "Netflix speakers": no "from", so only the exact name of an employer in the program counts
# ("keynote speakers", "AI speakers" are not companies)
_BARE = re.compile(r"^(?:(?:the|all|any|list|show me|how many|which|who are|what)\s+)*(?P<x>.+?)\s+speakers?(?:\s+(?:are|were)(?:\s+there)?)?$", re.I)
_TAIL = re.compile(r"\s+(here|there|presenting|speaking|present|speak|talking|attending|giving talks|this year|in 2026)$", re.I)


def _n(k: int, one: str, many: str | None = None) -> str:
    return f"{k} {one if k == 1 else many or one + 's'}"


def _place(conference: str | None) -> str:
    return f"at {LABEL[conference]}" if conference else "across the four programs"


def answer(question: str, conference: str | None = None) -> dict | None:
    """{"text", "session_ids", "tool_calls"} or None."""
    q = " ".join(question.split()).strip(" ?!.")
    named = [c for c, rx in CONF.items() if re.search(rf"\b({rx})\b", q, re.I)]
    if len(named) > 1:
        return None
    conference = named[0] if named else conferences.resolve(conference)
    q = _WHERE.sub("", q).strip(" ,")
    if _RANK.search(q) and _RANK_VERB.search(q) and not _TOPIC.search(q):
        return _ranking(conference)
    for rx in _FROM:
        if m := rx.match(q):
            x = m["x"].strip(" ,\"'“”")
            while (y := _TAIL.sub("", x)) != x:
                x = y
            found = sessions.speakers_by_company(x, conference) if re.search(r"\w", x) else None
            # unknown here but known elsewhere is still an answer: "none at this event"
            if found and (found["total"] or (conference and sessions.speakers_by_company(x)["total"])):
                return _company(x, found, conference)
            return None
    if (m := _BARE.match(_TAIL.sub("", q))) and (name := _as_written(m["x"].strip(" ,\"'“”"))):
        return _company(name, sessions.speakers_by_company(name, conference), conference)
    return None


def _several(c: dict) -> str:
    """Why the conferences add up to more than the company's speakers, when they do."""
    if not (k := c["at_several"]):
        return ""
    extra = sum(c["conferences"].values()) - c["speakers"]
    return f"; {_n(k, 'person', 'people')} spoke at {'two' if extra == k else 'more than one'}"


def _ranking(conference: str | None) -> dict:
    r = sessions.rank_companies(conference)
    cs = r["companies"]
    floor = 2 if conference else 3
    L = [f"Speakers come from **{r['total']} companies and other organizations** {_place(conference)}. "
         "This counts people, not talks: someone who spoke twice counts once.", ""]
    for c in (c for c in cs if c["speakers"] >= floor):
        where = "" if conference else " (" + ", ".join(
            f"{LABEL[k].replace('QCon ', '').replace('AI ', '')} {c['conferences'][k]}"
            for k in LABEL if k in c["conferences"]) + _several(c) + ")"
        L.append(f"- **{c['company']}** — {_n(c['speakers'], 'speaker')}{where}")
    for n in range(floor - 1, 0, -1):
        if names := sorted((c["company"] for c in cs if c["speakers"] == n), key=str.lower):
            L += ["", f"**{_n(n, 'speaker')} each ({len(names)}):** {', '.join(names)}"]
    if k := r["speakers_with_no_company_in_title"]:
        L += ["", f"Employers come from speakers' job titles; {_n(k, 'speaker names', 'speakers name')} none."]
    return {"text": "\n".join(L), "session_ids": [],
            "tool_calls": [{"name": "rank_companies", "args": {"conference": conference or ""}}]}


def _as_written(x: str) -> str | None:
    """The company's name as the program writes it, when `x` is the same words."""
    known = {sessions.fold(c["company"]).replace(" ", ""): c["company"] for c in sessions.rank_companies()["companies"]}
    return known.get(sessions.fold(x).replace(" ", ""))


def _company(x: str, f: dict, conference: str | None) -> dict:
    name = _as_written(x) or x
    talks = {(s["title"], s["conference"]) for p in f["speakers"] for s in p["sessions"]}
    if not f["total"]:
        L = [f"No speaker {_place(conference)} has a job title at {name}. It does have speakers at other QCon 2026 events."]
    else:
        L = [f"**{_n(f['total'], 'speaker')} from {name}** {_place(conference)}, in {_n(len(talks), 'talk')}.", ""]
    for p in f["speakers"]:
        L.append(f"- **{p['name']}**, {p['title']}")
        L += [f"  - \"{s['title']}\" ({LABEL[s['conference']]})" for s in p["sessions"]]
    if f["title_mentions"]:
        L += ["", f"Their job title also mentions {name}, but may not mean they work there: "
              + ", ".join(p["name"] for p in f["title_mentions"]) + "."]
    if f["former"]:
        L += ["", f"Used to work there, according to their title: {', '.join(p['name'] for p in f['former'])}."]
    return {"text": "\n".join(L), "session_ids": [s["id"] for s in f["sessions"]],
            "tool_calls": [{"name": "find_company_speakers", "args": {"company": name, "conference": conference or ""}}]}
