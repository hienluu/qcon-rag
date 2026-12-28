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
import difflib
import functools
import re
import unicodedata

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


# -------------------------------------------------------------- speaker names
def fold(text: str) -> str:
    """Lower case, no accents or punctuation: "Böckeler's" -> "bockeler"."""
    t = re.sub(r"['’]s\b", "", text or "", flags=re.I).replace("'", "").replace("’", "")
    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", t.lower()))


def _forms(name: str) -> set[str]:
    """How people write a name: in full, or without the middle part or "PhD"."""
    w = [x for x in fold(name).split() if x != "phd"]
    return {" ".join(w)} | ({f"{w[0]} {w[-1]}", f"{w[1]} {w[-1]}"} if len(w) > 2 else set())


def _name_match(query: str, name: str) -> bool:
    q = fold(query)
    return bool(q) and (q in fold(name) or q in _forms(name))


def _name_index() -> dict[str, str]:
    return {f: n for r in load() for n in _speakers(r) for f in _forms(n) if " " in f}


def names_in(text: str) -> list[str]:
    """Speakers whose name appears in the text, in program spelling."""
    t = f" {fold(text)} "
    return list(dict.fromkeys(n for f, n in _name_index().items() if f" {f} " in t))


# Always capitalized in the program, but ordinary words in a question: these count only when
# the question capitalizes them too ("Ray", "Conductor").
_ORDINARY = set("""ablaze acts april august autopilot avalanche buffers cat classical claws clay coffee collider
    composer compromised computer conductor cursor designer dimension eat edition english excellence exemplar february
    feed gallery goldfish hall harmonious hat hibernation holly inspector institute lie lightning linear march members
    migrator nation notation outlook overflow paper perception pixel planner playbooks polar portfolio ramp ray render
    revenge sheets snap soap sonnet spark spectre stuffed touchpoints transformers tuesday university urls volcano
    vortex weakly wise""".split())
_EVENT_WORDS = {"qcon", "qconai", "sf", "london", "boston", "york"}         # the conferences, not a subject
_WORD = re.compile(r"[A-Za-z][A-Za-z0-9]+")
RARE = 4        # a name in more talks than this is a topic, and ranking handles topics


@functools.lru_cache(maxsize=1)
def _term_index() -> dict[str, set[str]]:
    """Names of products, projects and standards -> ids of the talks that mention them. A name is
    a word the abstracts never write in lower case ("Kafka", "eBPF"; not "kitchen"). A capital
    that only starts a sentence, or is in a title, proves nothing, so it doesn't make a name."""
    plain, names = set(), set()
    talks: dict[str, set[str]] = {}
    for r in load():
        title, text = r.get("title") or "", r.get("abstract") or ""
        for part in (title, text):
            for m in _WORD.finditer(part):
                w = m[0]
                talks.setdefault(w.lower(), set()).add(r["id"])
                if w.islower():
                    plain.add(w)
                elif re.search(r".[A-Z]|\d", w) or \
                        (part is text and re.search(r"[a-z0-9,;)][\"'”’]?\s+[\"'“‘(]*$", text[max(0, m.start() - 6):m.start()])):
                    names.add(w.lower())
    return {w: talks[w] for w in names - plain - _EVENT_WORDS}


def is_slot(r: dict) -> bool:
    """A place in the schedule rather than a talk: unconferences, sponsored sessions not yet
    announced, registration-only meetings. Nothing to learn from, so topic answers skip them."""
    if r.get("speakers"):
        return False
    return bool(re.match(r"(unconference|sponsored session)\b", r.get("title") or "", re.I)
                or len((r.get("abstract") or "").split()) < 10)


def talks_naming(question: str, conference: str | None = None) -> list[str]:
    """Talks that mention a rarely mentioned name the question uses: "lessons from running
    Cassandra" -> the one talk that says Cassandra. Rarest name first."""
    idx = _term_index()
    here = {r["id"] for r in load() if _in_conf(r, conference)}
    found = []
    for w in dict.fromkeys(_WORD.findall(question)):
        k = w.lower()
        if k in idx and len(idx[k]) <= RARE and not (k in _ORDINARY and (w.islower() or question.startswith(w))):
            found.append(sorted(idx[k] & here))
    return list(dict.fromkeys(s for ids in sorted(found, key=len) for s in ids))


def similar_names(name: str, n: int = 3) -> list[str]:
    """Speakers with a name close to a misspelled one, best first."""
    idx = _name_index()
    return list(dict.fromkeys(idx[f] for f in difflib.get_close_matches(fold(name), idx, n=n, cutoff=0.75)))


def is_person_question(question: str) -> bool:
    """True when a question asks who someone is or what they speak about, and
    nothing else: "who is Salina Wu?", "tell me about Salina Wu", "Salina Wu"."""
    q = re.sub(r"['’]s\b", " is", question.strip(), count=1, flags=re.I) \
        if re.match(r"who['’]s\b", question.strip(), re.I) else question
    left = f" {fold(q)} "
    named = names_in(q)                         # names first: "an" is filler, but not in "Danielle An"
    for f in sorted({f for n in named for f in _forms(n)}, key=len, reverse=True):
        left = left.replace(f" {f} ", " ")
    words = [w for w in left.split() if w not in _PERSON_WORDS]
    if named:
        return not words                        # names and nothing else
    if not words or len(words) > 5:
        return False
    # someone not in the program still deserves an exact "no": "Who is John Smithson?"
    if re.fullmatch(r"\s*[Ww]ho(?:['’]s| is)(?: [A-Z][\w.'’-]*[a-z.]){2,4}\s*\??\s*", question):
        return True
    rest = " ".join(words)
    parts = {w for r in load() for n in _speakers(r) for w in fold(n).split()}
    asks_who = bool(re.match(r"\s*(who|tell me about)\b", question, re.I))
    return (len(words) > 1 and bool(similar_names(rest, 1))) \
        or (asks_who and len(words) == 1 and words[0] in parts and len(words[0]) > 2)


_PERSON_WORDS = frozenset("""who is are was tell me more about what does do did talk talks talking speak
speaks speaking session sessions presentation presentations present presents the a an of by from for and
speaker speakers bio background profile s any at qcon phd""".split())


def _mentions(rec: dict, text: str) -> bool:
    """The words appear, in order, in the title, topics or abstract (a final "s" is optional)."""
    want = fold(text)
    if not want:
        return False
    hay = f" {fold(' '.join([rec.get('title') or '', *(rec.get('topics') or []), rec.get('abstract') or '']))} "
    stem = want[:-1] if want.endswith("s") and len(want) > 3 else want
    return any(f" {w} " in hay for w in (want, stem, stem + "s"))


def mention(rec: dict, text: str, width: int = 150) -> dict | None:
    """Where a session mentions the words, copied from its record: why it matched.

    strength: 3 in the title, 2 more than once in the abstract, 1 once or only as a
    topic tag. `quote` is [before, match, after], or None if there is nothing to quote."""
    if not _mentions(rec, text):
        return None
    words = fold(text).split()
    if len(" ".join(words)) > 3 and words[-1].endswith("s"):
        words[-1] = words[-1][:-1]
    rx = re.compile(r"(?<![^\W_])" + r"[\W_]+".join(map(re.escape, words)) + r"s?(?![^\W_])", re.I)
    body = " ".join((rec.get("abstract") or "").split())
    hits = list(rx.finditer(body))
    title = rx.search(rec.get("title") or "")
    out = {"where": "title" if title else "abstract" if hits else "topic",
           "strength": 3 if title else 2 if len(hits) > 1 else 1,
           "match": title.group() if title else None, "quote": None, "topic": None}
    if title:                            # the title is on show already
        return out
    if not hits:
        out["topic"] = next((t for t in rec.get("topics") or [] if rx.search(t)), None)
        return out
    m = hits[0]
    # the sentence around it, cut at a word when long
    start = max((e.end() for e in re.finditer(r"[.!?]\s+", body[:m.start()])), default=0)
    stop = re.search(r"[.!?](?=\s|$)", body[m.end():])
    end = m.end() + stop.end() if stop else len(body)
    room = max(40, (width - len(m.group())) // 2)
    before, after = body[start:m.start()], body[m.end():end]
    # room one side doesn't need goes to the other
    left, right = max(room, 2 * room - len(after)), max(room, 2 * room - len(before))
    if len(before) > left:
        before = "…" + before[-left:].partition(" ")[2]
    if len(after) > right:
        after = after[:right].rpartition(" ")[0].rstrip(" ,;:—–-") + "…"
    out["quote"] = [before, m.group(), after]
    return out


def mentions(ids: list[str], texts: list[str]) -> dict[str, dict]:
    """{session id: its strongest `mention` of any of the texts}."""
    recs = {r["id"]: r for r in load()}
    out = {}
    for i in ids:
        found = [m for t in texts if i in recs and (m := mention(recs[i], t))]
        if found:
            out[i] = max(found, key=lambda m: m["strength"])
    return out


def _matches(rec: dict, date, kind, location, speaker, topic, min_speakers=0,
             conference=None, track=None, text=None) -> bool:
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
    if speaker and not any(_name_match(speaker, n) for n in _speakers(rec)):
        return False
    if topic:
        hay = " ".join(rec.get("topics") or []) + " " + (rec.get("title") or "")
        if topic.lower() not in hay.lower():
            return False
    if text and not _mentions(rec, text):
        return False
    # "sessions with >1 speaker" is a different question from "speakers with >1
    # session" (which is group_by='speaker' + min_count). Without this the agent
    # cannot express it at all, and will improvise a confident wrong answer.
    if min_speakers and len(_speakers(rec)) < min_speakers:
        return False
    return True


def speaker_titles(rec: dict) -> list[str]:
    """'Jason Zhou — Digital Natives GTM @OpenAI, ...': who someone is, not just their name."""
    return [s["name"] + (f" — {s['tagline']}" if s.get("tagline") else "")
            for s in rec.get("speakers") or [] if s.get("name")]


def summarize(rec: dict) -> dict:
    out = {f: rec.get(f) for f in SUMMARY_FIELDS}
    out["speakers"] = _speakers(rec)
    out["speaker_titles"] = speaker_titles(rec)
    out["topics"] = rec.get("topics") or []
    return out


# --------------------------------------------------------------------------
def filter_sessions(date: str | None = None, kind: str | None = None,
                    location: str | None = None, speaker: str | None = None,
                    topic: str | None = None, sort: str | None = None,
                    limit: int | None = None, min_speakers: int = 0,
                    conference: str | None = None, track: str | None = None,
                    text: str | None = None) -> dict:
    """Exact metadata filter. Returns {'total', 'returned', 'sessions'}.

    `total` is the count *before* `limit`, so a truncated result never reads as
    a complete one — the difference between "3 sessions" and "3 of 26".
    """
    conference = conferences.resolve(conference)
    date = require_date(date, conference)
    rows = [r for r in load()
            if _matches(r, date, kind, location, speaker, topic, min_speakers,
                        conference, track, text)]

    keys = {"time": lambda r: (r.get("date") or "", r.get("start_time") or ""),
            "start_time": lambda r: (r.get("date") or "", r.get("start_time") or ""),
            "date": lambda r: (r.get("date") or "", r.get("start_time") or ""),
            "title": lambda r: (r.get("title") or "").lower(),
            "location": lambda r: (r.get("location") or "")}
    rows.sort(key=keys.get(sort or "time", keys["time"]))

    total = len(rows)
    by_conf = dict(collections.Counter(r.get("conference_id") for r in rows))
    if limit:
        rows = rows[:limit]
    out = {"total": total, "returned": len(rows),
           "sessions": [summarize(r) for r in rows]}
    if not conference:                  # one call answers "how many, and where"
        out["by_conference"] = by_conf
    if speaker:
        if not total:
            out["did_you_mean"] = similar_names(speaker)
        if 0 < len(rows) <= 6:          # about a person: say what they do and speak about
            for r, s in zip(rows, out["sessions"]):
                s["abstract"] = " ".join((r.get("abstract") or "").split())[:900]
                s["speaker_bios"] = {p["name"]: " ".join(p["bio"].split()) for p in r["speakers"]
                                     if p.get("bio") and _name_match(speaker, p.get("name") or "")}
            # beside the data, where the model heeds it; the standing instruction alone was not enough
            bios = " ".join(b for s in out["sessions"] for b in s["speaker_bios"].values())
            if not re.search(r"\b(he|she|his|her|him)\b", bios, re.I):
                out["note"] = ("Pronouns are not published for this speaker. Write their name or 'they'; "
                               "do not write he, she, his or her. Do not mention that a bio is missing.")
    return out


def aggregate_sessions(group_by: str | None = None, date: str | None = None,
                       kind: str | None = None, location: str | None = None,
                       speaker: str | None = None, topic: str | None = None,
                       min_count: int = 1, min_speakers: int = 0,
                       conference: str | None = None, track: str | None = None,
                       text: str | None = None, min_conferences: int = 1) -> dict:
    """Exact counts, optionally grouped.

    group_by: conference | date | day_of_week | kind | location | track |
              speaker | topic | title | None
    min_count: only return groups with at least this many sessions — this is
    what answers "which speaker gives more than one talk?" in a single call.
    min_conferences: only groups found at this many conferences: people who spoke
    at two events (speaker), or talks given twice (title).
    """
    conference = conferences.resolve(conference)
    date = require_date(date, conference)
    rows = [r for r in load()
            if _matches(r, date, kind, location, speaker, topic, min_speakers,
                        conference, track, text)]
    if group_by == "conference":
        group_by = "conference_id"

    if not group_by:
        return {"total": len(rows), "group_by": None, "groups": None}

    counts: collections.Counter[str] = collections.Counter()
    members: dict[str, list[str]] = collections.defaultdict(list)
    where: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    label: dict[str, str] = {}
    ungrouped = 0
    for r in rows:
        # Multi-valued and often absent (2 sessions have no speaker, 18 have
        # no topics). A placeholder bucket would be counted as if it were a
        # real speaker/topic — "which speaker has 2 talks?" would return the
        # unconference placeholder alongside the true answer. Skip instead,
        # and report how many were skipped rather than hiding it.
        if group_by == "speaker":
            keys = _speakers(r)
        elif group_by == "topic":
            keys = r.get("topics") or []
        elif group_by == "title":           # the same talk given twice; slots with no speaker share stock titles
            keys = [r["title"]] if _speakers(r) and r.get("title") else []
        elif group_by == "track":           # only London and SF publish tracks
            keys = [r["track"]] if r.get("track") else []
        else:
            keys = [str(r.get(group_by) or "(none)")]
        if not keys:
            ungrouped += 1
        for kk in keys:
            k = fold(kk) if group_by == "title" else kk
            label.setdefault(k, kk)
            counts[k] += 1
            where[k][r.get("conference_id")] += 1
            members[k].append(r.get("title") or r.get("slug"))

    groups = [{"key": label[k], "count": n, "conferences": dict(where[k]), "sessions": members[k]}
              for k, n in counts.most_common() if n >= min_count and len(where[k]) >= min_conferences]
    # "total" is sessions whatever the grouping: say so, or it gets read as "295 speakers"
    return {"total": len(rows), "total_counts": "sessions", "group_by": group_by, "groups": groups,
            "n_groups": len(groups), f"distinct_{group_by}s": len(counts), "ungrouped": ungrouped}


# ------------------------------------------------------------------ companies
# Employers are only in the speaker's title line: "GTM @OpenAI, Previously @Pryon".
_PAST = re.compile(r"\b(?:previously|formerly|former|ex)\b[\s-]*"
                   r"(.*?)(?=\s\|\s|\b(?:now|currently)\b|$)", re.I)
_AT = re.compile(r"(?:@\s*|\bat (?=[A-Z]))"
                 r"(.+?)(?=@|,|;|\(|\s[-–—|/]\s|\s(?:and|&)\s(?!Co\b)|\s[A-Z][a-z]+ing\s|$)")


def _split_title(tagline: str | None) -> tuple[str, str]:
    """(what the title says about now, what it says about earlier jobs)"""
    t = tagline or ""
    return _PAST.sub(" ", t), " | ".join(m[1] for m in _PAST.finditer(t))


def _employers(text: str) -> list[str]:
    return [m[1].strip(" .") for m in _AT.finditer(text) if m[1].strip(" .")]


# The same employer under several names, and spellings to show. Keys are `fold`ed.
_COMPANY = {"nu": "Nubank", "yugabytedb": "Yugabyte", "tesco plc": "Tesco", "tesco technology": "Tesco",
            "walmart global tech": "Walmart", "walmart in applied ai": "Walmart", "red hat ai": "Red Hat",
            "adobe photoshop": "Adobe", "apollographql": "Apollo GraphQL", "blackrock": "BlackRock",
            "jp morgan chase": "JPMorganChase", "jpmorganchase": "JPMorganChase", "totvs": "TOTVS",
            "tessl ai": "Tessl",
            "snowflake co founder of fight health insurance": "Snowflake",
            "truelayer and co organiser of rust london": "TrueLayer"}
# After an "@" in a title, but not an employer: a podcast, blog, event, community, or "... @ Scale".
_NOT_EMPLOYERS = {"scale", "software misadventures", "surfingcomplexity blog", "kubecon", "ai native developer community"}


def _company_name(employer: str) -> str:
    return _COMPANY.get(fold(employer), employer.strip('" '))


def _has_name(text: str, name: str) -> bool:
    """Whole words only, ignoring case, spaces and punctuation: "Open AI" is OpenAI
    and "Google" covers "Google Cloud", but "Meta" is not "Metaflow"."""
    words = re.findall(r"\w+", text.lower())
    want = "".join(re.findall(r"\w+", name.lower()))
    return any("".join(words[i:j]) == want
               for i in range(len(words)) for j in range(i + 1, len(words) + 1))


def _slot(r: dict) -> dict:
    return {"title": r.get("title"), "conference": r.get("conference_id"), "date": r.get("date"),
            "start_time": r.get("start_time"), "location": r.get("location")}


def speakers_by_company(company: str, conference: str | None = None) -> dict:
    """Every speaker whose title names `company`, split by what the title says.

    `total` counts people in `speakers` (work there now). `title_mentions` name it
    without an "@", so it may or may not be the employer; `former` left it."""
    company = (company or "").strip().lstrip("@").strip()
    if not re.search(r"\w", company):
        raise ValueError("company is required, e.g. 'OpenAI'")
    conference = conferences.resolve(conference)
    found: dict[str, dict[str, dict]] = {"speakers": {}, "title_mentions": {}, "former": {}}
    known: set[str] = set()
    sessions, untitled = [], 0
    rows = sorted((r for r in load() if _in_conf(r, conference)),
                  key=lambda r: (r.get("date") or "", r.get("start_time") or ""))
    for r in rows:
        here = False
        for s in r.get("speakers") or []:
            if not s.get("name"):
                continue
            untitled += not s.get("tagline")
            now, past = _split_title(s.get("tagline"))
            known.update(_employers(now) + _employers(past))
            if any(_has_name(e, company) or _has_name(_company_name(e), company) for e in _employers(now)):
                kind = "speakers"
            elif _has_name(now, company):
                kind = "title_mentions"
            elif _has_name(past, company):
                kind = "former"
            else:
                continue
            here |= kind != "former"
            p = found[kind].setdefault(s["name"], {"name": s["name"], "title": s["tagline"], "sessions": []})
            p["sessions"].append(_slot(r))
        if here:
            sessions.append({"id": r["id"], "title": r.get("title")})
    out = {"company": company, "conferences_checked": [conference] if conference else list(conferences.CONFERENCES),
           "total": len(found["speakers"]), **{k: list(v.values()) for k, v in found.items()},
           "sessions": sessions, "speakers_without_a_title": untitled}
    # near misses: a longer spelling ("JPMorgan" / "JPMorganChase") always, typos only if nobody matched
    by_key = {"".join(re.findall(r"\w+", k.lower())): k for k in sorted(known) if not _has_name(k, company)}
    want = "".join(re.findall(r"\w+", company.lower()))
    close = [k for k in by_key if len(want) > 3 and k.startswith(want)]
    if not found["speakers"]:
        close += [k for k in difflib.get_close_matches(want, by_key, n=3, cutoff=0.75) if k not in close]
    out["did_you_mean"] = [by_key[k] for k in close[:3]]
    return out


_ROLES = {"cto": "chief technology officer", "ceo": "chief executive officer", "cpo": "chief product officer",
          "cio": "chief information officer", "ciso": "chief information security officer",
          "vp": "vice president", "svp": "senior vice president", "founder": "cofounder", "phd": "ph d"}


def speakers_by_job_title(job_title: str, conference: str | None = None) -> dict:
    """Every speaker whose CURRENT title has these words, e.g. "CTO" or "principal engineer".

    All the words must be in one comma-separated part of the title, so "principal
    engineer" finds "Principal Software Engineer @X" but not a principal at one
    place who wrote a book for engineers."""
    want = fold(job_title)
    if not want:
        raise ValueError("job_title is required, e.g. 'CTO'")
    if want not in _ROLES and want.endswith("s"):
        want = want[:-1]
    short = {v: k for k, v in _ROLES.items()}.get(want)
    options = [set(x.split()) for x in (want, _ROLES.get(want), short) if x]
    conference = conferences.resolve(conference)
    people: dict[str, dict] = {}
    sessions = []
    for r in sorted((r for r in load() if _in_conf(r, conference)),
                    key=lambda r: (r.get("date") or "", r.get("start_time") or "")):
        for s in r.get("speakers") or []:
            now, _ = _split_title(s.get("tagline"))
            parts = [set(fold(x).split()) for x in re.split(r"[,|]", now)]
            if s.get("name") and any(o <= p for o in options for p in parts):
                people.setdefault(s["name"], {"name": s["name"], "title": s["tagline"],
                                              "sessions": []})["sessions"].append(_slot(r))
                if not sessions or sessions[-1]["id"] != r["id"]:
                    sessions.append({"id": r["id"], "title": r.get("title")})
    return {"job_title": job_title, "total": len(people), "speakers": list(people.values()), "sessions": sessions}


def rank_companies(conference: str | None = None) -> dict:
    """How many people each company has speaking, most first. Teams that publish
    under a longer name ("Google Cloud", "Google DeepMind") count for the company."""
    conference = conferences.resolve(conference)
    squash = lambda t: "".join(fold(t).split())
    jobs: dict[str, dict[str, set[str]]] = {}         # person -> employer -> conferences whose title names it
    for r in load():
        for s in r.get("speakers") or []:
            if s.get("name") and _in_conf(r, conference):
                mine = jobs.setdefault(s["name"], {})
                for e in _employers(_split_title(s.get("tagline"))[0]):
                    if fold(e) not in _NOT_EMPLOYERS:
                        mine.setdefault(_company_name(e), set()).add(r["conference_id"])
    known = {squash(c): c for r in load() for s in r.get("speakers") or []
             for e in _employers(_split_title(s.get("tagline"))[0]) if (c := _company_name(e))}

    def parent(e: str) -> str:
        w = fold(e).split()
        return next((known[k] for i in range(1, len(w)) if (k := "".join(w[:i])) in known), known.get(squash(e), e))

    out: dict[str, dict] = {}
    for name, employers in jobs.items():
        mine: dict[str, set[str]] = {}
        for e, confs in employers.items():
            mine.setdefault(parent(e), set()).update(confs)
        for c, confs in mine.items():
            d = out.setdefault(c, {"company": c, "speakers": 0, "conferences": collections.Counter(),
                                   "at_several": 0, "names": []})
            d["speakers"] += 1
            d["conferences"].update(confs)
            d["at_several"] += len(confs) > 1        # why the conferences can add up to more than "speakers"
            d["names"].append(name)
    rows = sorted(out.values(), key=lambda d: (-d["speakers"], d["company"].lower()))
    for i, d in enumerate(rows):
        d["conferences"] = dict(d["conferences"])
        if i >= 15:
            del d["names"]                          # enough detail for a ranking; the rest is a list
    return {"total": len(rows), "companies": rows,
            "speakers_with_no_company_in_title": sum(not e for e in jobs.values())}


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
        ("nyc total", aggregate_sessions(conference="NYC")["total"], 41),
        ("nyc keynotes", aggregate_sessions(kind="keynote", conference="nyc-2026")["total"], 2),
        ("nyc 'Dec 15' normalizes", filter_sessions(date="Dec 15")["total"], 22),
        ("london total", aggregate_sessions(conference="London")["total"], 102),
        ("london keynotes", aggregate_sessions(kind="keynote", conference="london-2026")["total"], 4),
        ("london 'Mar 17' normalizes", filter_sessions(date="Mar 17")["total"], 38),
        ("london monday", filter_sessions(date="monday", conference="london-2026")["total"], 35),
        ("all conferences", aggregate_sessions()["total"], 295),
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
