#!/usr/bin/env python3
"""Offline insight layer: themes, approaches, tensions and companies.

The retrieval index answers questions someone already thought to ask. This
builds the map that lets the UI suggest the ones they didn't: sessions are
clustered by what they are about, and a model names each cluster and pulls out
the distinct approaches, disagreements and failure stories inside it.

  .venv/bin/python build_insights.py            # cluster + label (cached)
  .venv/bin/python build_insights.py --k 18     # different theme count
  .venv/bin/python build_insights.py --sweep    # print cluster quality per k, no LLM

Outputs (committed, so the themes are reviewable in a diff):
  insights/insights.json   what the UI and agent read
  insights/themes.md       the same, laid out for a human review pass

Caches in insights/.cache/ (gitignored) make re-runs free: embeddings are keyed
by text, labels by the exact set of sessions in a theme. Change the members of
a theme and only that theme is re-labelled.

Why fresh embeddings rather than the ones in Chroma: indexed chunks start with a
header naming the conference, date and room. Clustering those groups talks by
event and schedule as much as by subject. Here only title + abstract are
embedded, with the CLUSTERING task type.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import re
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from dotenv import load_dotenv

import embeddings
import tracing
from sitemaps import conferences

ROOT = pathlib.Path(__file__).parent
OUT_DIR = ROOT / "insights"
CACHE = OUT_DIR / ".cache"

EMBED_MODEL = embeddings.MODEL
# Offline, ~20 calls per build: the "quality" tier from llm.py (Gemini flash by
# default, LLM_MODEL_QUALITY on an OpenAI-compatible endpoint). Embeddings for
# clustering come from embeddings.py.
import llm  # noqa: E402
INSIGHT_MODEL = llm.model_name("quality")
AREAS = 8           # top-level areas on the map
MAX_THEME = 16      # an area bigger than this is split into themes of ~12
SEED = 7
ABSTRACT_CHARS = 1600
# Tensions and lessons are still generated and stored (kept in the label cache,
# so turning them back on costs nothing) but are not shown or reviewed until
# each one is checked against a verbatim quote. Mirrors the flag in atlas.html.
SHOW_TENSIONS_AND_LESSONS = False


# --------------------------------------------------------------------------- data
# Format slots, not talks: their boilerplate abstracts cluster with each other.
PLACEHOLDER = re.compile(r"^(unconference|sponsored session)", re.I)
MIN_THEME = 3


def load_sessions() -> list[dict]:
    """Sessions worth clustering. Slots with no abstract carry only a title,
    and unconference/sponsored slots share boilerplate; neither is a subject."""
    return [r for r in conferences.load_all()
            if (r.get("abstract") or "").strip() and not PLACEHOLDER.match(r["title"] or "")]


def cluster_text(r: dict) -> str:
    return f"{r['title']}\n\n{r['abstract']}"


def company_of(tagline: str | None) -> str | None:
    """'Staff Engineer @DoorDash, Previously @Uber' -> 'DoorDash'.

    The first @ is the current employer by QCon's tagline convention. Cut at the
    first separator; a capitalized -ing word ('@Netflix Building ...') starts a
    description, not a company name."""
    if not tagline:
        return None
    if "@" in tagline:
        rest = tagline.split("@", 1)[1]
    elif m := re.search(r"\bat ([A-Z][\w.&-]*(?: [A-Z][\w.&-]*)*)", tagline):
        rest = m.group(1)                       # "Staff Engineer at Sonar"
    else:
        return None
    rest = re.split(r",|\(|\s[-–—|/]\s|;|\s+(?:[Pp]reviously|and|&)\s", rest)[0]
    words = []
    for w in rest.split():
        if re.fullmatch(r"[A-Z][a-z]+ing", w) or w.lower() in {"for", "on", "in", "of", "the", "to", "with"}:
            break
        words.append(w)
    name = " ".join(words).strip(" .")
    return name or None


# ---------------------------------------------------------------------- embedding
def embed(texts: list[str]) -> np.ndarray:
    """Embeddings cached per model and keyed by text hash; only new texts cost
    an API call."""
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"embeddings-{embeddings.CURRENT.slug}.json"
    cache = json.loads(path.read_text()) if path.exists() else {}
    keys = [hashlib.sha256(t.encode()).hexdigest()[:24] for t in texts]
    todo = [(k, t) for k, t in zip(keys, texts) if k not in cache]
    if todo:
        for i in range(0, len(todo), 32):
            batch = todo[i:i + 32]
            vecs = embeddings.CURRENT.embed_for_clustering([t for _, t in batch])
            for (k, _), v in zip(batch, vecs):
                cache[k] = v.tolist()
            path.write_text(json.dumps(cache))         # per batch: a 429 loses nothing
            print(f"  embedded {min(i + 32, len(todo))}/{len(todo)}")
    v = np.asarray([cache[k] for k in keys], dtype=np.float32)
    return embeddings.normalize(v)     # older cache files hold raw vectors


# --------------------------------------------------------------------- clustering
def kmeans(X: np.ndarray, k: int, seed: int = SEED, restarts: int = 40,
           iters: int = 100) -> tuple[np.ndarray, np.ndarray]:
    """Spherical k-means (cosine), k-means++ init, best of `restarts`.

    Deterministic for a given seed, so theme ids are stable across rebuilds of
    the same data — the review notes and label cache depend on that."""
    rng = np.random.default_rng(seed)
    best = (None, None, -np.inf)
    for _ in range(restarts):
        c = [X[rng.integers(len(X))]]
        for _ in range(k - 1):
            d = 1 - np.max(X @ np.asarray(c).T, axis=1)
            d = np.clip(d, 0, None) ** 2
            c.append(X[rng.choice(len(X), p=d / d.sum())])
        C = np.asarray(c)
        for _ in range(iters):
            lab = np.argmax(X @ C.T, axis=1)
            newC = np.stack([X[lab == j].mean(0) if np.any(lab == j) else C[j]
                             for j in range(k)])
            newC /= np.linalg.norm(newC, axis=1, keepdims=True)
            if np.allclose(newC, C):
                break
            C = newC
        lab, C = _absorb_small(X, lab, C)
        score = float(np.sum(X * C[lab]))            # total cosine to own centroid
        if score > best[2]:
            best = (lab, C, score)
    lab, C, _ = best
    # order themes largest first so ids read naturally in the review
    k = len(C)
    order = sorted(range(k), key=lambda j: -int(np.sum(lab == j)))
    remap = {old: new for new, old in enumerate(order)}
    return np.array([remap[l] for l in lab]), C[order]


def _absorb_small(X, lab, C):
    """A 'theme' of one or two talks is an outlier, not a theme: hand its
    sessions to their next-closest theme and drop it. k may end up smaller."""
    while True:
        sizes = np.bincount(lab, minlength=len(C))
        small = [j for j in range(len(C)) if sizes[j] < MIN_THEME]
        if not small or len(C) - len(small) < 2:
            break
        keep = [j for j in range(len(C)) if j not in small]
        C = C[keep]
        lab = np.argmax(X @ C.T, axis=1)
        C = np.stack([X[lab == j].mean(0) for j in range(len(C))])
        C /= np.linalg.norm(C, axis=1, keepdims=True)
        lab = np.argmax(X @ C.T, axis=1)
    return lab, C


def two_level(X: np.ndarray, n_areas: int):
    """Areas first, then split any area too big to read as one theme.

    Flat k-means on this corpus gives three ~30-talk 'production agents'
    clusters and a tail of 3-talk ones: the program is dense in one region.
    Splitting only the dense areas gives themes of similar size, and the area
    becomes the map's top level. Returns theme labels, theme centroids, and
    the area of each theme."""
    alab, _ = kmeans(X, n_areas)
    lab = np.empty(len(X), dtype=int)
    cents, area_of = [], []
    for a in range(alab.max() + 1):
        idx = np.where(alab == a)[0]
        sub = (kmeans(X[idx], math.ceil(len(idx) / 12))[0]
               if len(idx) > MAX_THEME else np.zeros(len(idx), dtype=int))
        # one k-means pass can still leave a lopsided split (28/10/5/3 once
        # London joined); split any theme that is still too big, until none is
        while True:
            sizes = np.bincount(sub)
            big = [j for j in range(len(sizes)) if sizes[j] > MAX_THEME]
            if not big:
                break
            part = np.where(sub == big[0])[0]
            s2 = kmeans(X[idx[part]], math.ceil(len(part) / 12))[0]
            if s2.max() == 0:
                break
            for s in range(1, s2.max() + 1):
                sub[part[s2 == s]] = sub.max() + 1
        for j in range(sub.max() + 1):
            members = idx[sub == j]
            lab[members] = len(cents)
            c = X[members].mean(0)
            cents.append(c / np.linalg.norm(c))
            area_of.append(a)
    return lab, np.asarray(cents), area_of


def previous_assignment() -> tuple[dict, dict] | None:
    """Theme of each talk, and area of each theme, from the committed build.

    Themes are a reviewed taxonomy, not a disposable cache. k-means on this
    corpus is unstable: re-embedding ~60 edited abstracts reshuffled all 18
    themes, which would silently void every review edit. So membership is
    frozen once it exists; only descriptions are regenerated."""
    path = OUT_DIR / "insights.json"
    if not path.exists():
        return None
    d = json.loads(path.read_text())
    theme_of = {sid: m["theme"] for sid, m in d["sessions"].items() if m.get("theme") is not None}
    area_of = {th["id"]: th["area"] for th in d["themes"]}
    return theme_of, area_of


def keep_assignment(X, recs, theme_of: dict, area_of: dict):
    """Reuse prior membership. Talks new to the data join the nearest theme
    centroid; talks that left the data drop out; emptied themes disappear and
    the rest are renumbered in order, keeping ids stable when nothing empties."""
    old_ids = sorted({theme_of[r["id"]] for r in recs if r["id"] in theme_of})
    remap = {old: new for new, old in enumerate(old_ids)}
    lab = np.full(len(recs), -1)
    for i, r in enumerate(recs):
        if r["id"] in theme_of:
            lab[i] = remap[theme_of[r["id"]]]
    C = np.stack([X[lab == j].mean(0) for j in range(len(old_ids))])
    C /= np.linalg.norm(C, axis=1, keepdims=True)
    new = np.where(lab < 0)[0]
    if len(new):
        lab[new] = np.argmax(X[new] @ C.T, axis=1)
        C = np.stack([X[lab == j].mean(0) for j in range(len(old_ids))])
        C /= np.linalg.norm(C, axis=1, keepdims=True)
    return lab, C, [area_of[o] for o in old_ids], len(new)


def silhouette(X: np.ndarray, lab: np.ndarray) -> float:
    D = 1 - X @ X.T
    s = []
    for i in range(len(X)):
        same = lab == lab[i]
        if same.sum() <= 1:
            s.append(0.0)
            continue
        a = D[i, same].sum() / (same.sum() - 1)
        b = min(D[i, lab == j].mean() for j in set(lab.tolist()) if j != lab[i])
        s.append((b - a) / max(a, b))
    return float(np.mean(s))


# ------------------------------------------------------------------------ labeling
THEME_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "tagline": {"type": "string"},
        "summary": {"type": "string"},
        "approaches": {"type": "array", "items": {"type": "object", "properties": {
            "name": {"type": "string"}, "detail": {"type": "string"},
            "refs": {"type": "array", "items": {"type": "integer"}}},
            "required": ["name", "detail", "refs"]}},
        "tensions": {"type": "array", "items": {"type": "object", "properties": {
            "question": {"type": "string"},
            "sides": {"type": "array", "items": {"type": "object", "properties": {
                "position": {"type": "string"},
                "refs": {"type": "array", "items": {"type": "integer"}}},
                "required": ["position", "refs"]}}},
            "required": ["question", "sides"]}},
        "lessons": {"type": "array", "items": {"type": "object", "properties": {
            "lesson": {"type": "string"},
            "refs": {"type": "array", "items": {"type": "integer"}}},
            "required": ["lesson", "refs"]}},
        "lenses": {"type": "object", "properties": {
            "staff": {"type": "string"}, "architect": {"type": "string"},
            "director": {"type": "string"}},
            "required": ["staff", "architect", "director"]},
        "misfits": {"type": "array", "items": {"type": "integer"}},
    },
    "required": ["name", "tagline", "summary", "approaches", "tensions",
                 "lessons", "lenses", "misfits"],
}

THEME_PROMPT = """\
You are mapping the 2026 QCon conference programs for staff engineers,
architects and directors of engineering. Below are {n} sessions that an
embedding model grouped together. Your job is to say what this group is
actually about and what a technical leader would learn from it.

Rules:
- Use ONLY the abstracts below. They describe what a talk promises, not proven
  results: write "X describes ..." rather than "X achieved ...".
- Refer to sessions only by their [number]. Every claim needs refs.
- name: 2-4 words, specific ("Agent memory and state", not "AI").
- tagline: one sentence a leader would recognise as their own problem.
- summary: 3-4 sentences on the problem space and why it matters now.
- approaches: the DISTINCT ways teams tackle it (2-5). Group sessions by
  approach; do not list one approach per session.
- tensions: real disagreements or tradeoffs where sessions take different
  positions. Only if the abstracts support it; an empty list is fine.
- lessons: failure stories, anti-patterns, "what we'd do differently".
  Only if stated in an abstract; an empty list is fine.
- lenses: one sentence each on why this theme matters to a staff engineer
  (how it's built), an architect (tradeoffs, structure) and a director
  (team, cost, risk, adoption).
- misfits: numbers of sessions that do not belong in this group.

Sessions:
{sessions}
"""


def _session_block(i: int, r: dict) -> str:
    who = "; ".join(f"{s['name']} ({s.get('tagline') or 'n/a'})"
                    for s in r["speakers"] if s.get("name")) or "no speaker listed"
    ab = r["abstract"]
    if len(ab) > ABSTRACT_CHARS:
        ab = ab[:ABSTRACT_CHARS].rsplit(" ", 1)[0] + " ..."
    return f"[{i}] {r['title']}  ({r['conference']}, {r['kind']})\nSpeakers: {who}\n{ab}"


def label_theme(members: list[dict], model: str) -> dict:
    """One model call per theme, cached by what the model is shown: the members'
    text (not just their ids, so an edited abstract is re-described), the model
    and the prompt."""
    shown = "\n".join(_session_block(i + 1, r) for i, r in
                       enumerate(sorted(members, key=lambda r: r["id"])))
    key = hashlib.sha256((shown + model + THEME_PROMPT).encode()).hexdigest()[:24]
    path = CACHE / f"label-{key}.json"
    if path.exists():
        return json.loads(path.read_text())
    prompt = THEME_PROMPT.format(
        n=len(members),
        sessions="\n\n".join(_session_block(i + 1, r) for i, r in enumerate(members)))
    for attempt in range(3):
        try:
            out = llm.generate(prompt, model=model, schema=THEME_SCHEMA,
                               temperature=0.2).json()
            if not re.search(r"[.!?)\]\"]$", out["summary"].strip()):
                raise ValueError("summary cut off mid-sentence")
            break
        except Exception as e:                          # transient 5xx / bad JSON
            if attempt == 2:
                raise
            print(f"    retry after {type(e).__name__}: {e}")
            time.sleep(3 * (attempt + 1))
    path.write_text(json.dumps(out, indent=1))
    return out


def resolve_refs(obj, members: list[dict]):
    """refs [1-based ints] -> session ids; drops refs the model made up."""
    if isinstance(obj, dict):
        return {("sessions" if k == "refs" else k):
                ([members[i - 1]["id"] for i in v if 1 <= i <= len(members)]
                 if k == "refs" else resolve_refs(v, members))
                for k, v in obj.items()}
    if isinstance(obj, list):
        return [resolve_refs(x, members) for x in obj]
    return obj


NAMING_PROMPT = """\
These themes were named one at a time, so some names overlap or are vague.
Rename them as a set, for staff engineers, architects and engineering directors
scanning a map of the 2026 QCon programs.

- Theme names: 2-4 words, specific, and DISTINCT from every other theme — a
  reader must be able to tell any two apart from the names alone. Name the
  problem or practice ("Agent sandboxing", "AI code review"), not a vague
  quality ("Production AI", "Agentic systems").
- Themes sharing an area id are related. Give each area a 1-3 word name that
  covers its themes.
- Keep a current name if it is already specific and distinct.

{themes}
"""

NAMING_SCHEMA = {
    "type": "object",
    "properties": {
        "themes": {"type": "array", "items": {"type": "object", "properties": {
            "id": {"type": "integer"}, "name": {"type": "string"}},
            "required": ["id", "name"]}},
        "areas": {"type": "array", "items": {"type": "object", "properties": {
            "id": {"type": "integer"}, "name": {"type": "string"}},
            "required": ["id", "name"]}},
    },
    "required": ["themes", "areas"],
}


def name_pass(themes: list[dict], by_id: dict, model: str) -> dict:
    """One call that sees every theme, so names come out mutually distinct."""
    block = "\n\n".join(
        f"theme {th['id']} (area {th['area']}, {len(th['sessions'])} talks)\n"
        f"  current name: {th['name']}\n  tagline: {th['tagline']}\n"
        f"  approaches: {'; '.join(a['name'] for a in th['approaches'])}\n"
        "  typical talks:\n" + "\n".join(f"    - {by_id[s]['title']}" for s in th["sessions"][:6])
        for th in themes)
    prompt = NAMING_PROMPT.format(themes=block)
    key = hashlib.sha256((prompt + model).encode()).hexdigest()[:24]
    path = CACHE / f"names-{key}.json"
    if path.exists():
        out = json.loads(path.read_text())
    else:
        out = llm.generate(prompt, model=model, schema=NAMING_SCHEMA,
                           temperature=0.2).json()
        path.write_text(json.dumps(out, indent=1))
    return {"themes": {x["id"]: x["name"] for x in out["themes"]},
            "areas": {x["id"]: x["name"] for x in out["areas"]}}


def load_overrides() -> dict:
    """Reviewer edits, applied on every build so they survive re-runs.

      {"themes": {"5": {"name": "...", "tagline": "...", "short": "...", "anchor": "<session id>"}},
       "areas":  {"0": "..."},
       "moves":  {"<session id>": 3}}

    `short` is the one-line description on the front page (about 60 characters).
    `anchor` is any session the reviewer saw in that theme. Theme ids are
    stable for the same data, but adding a conference re-clusters; the anchor
    check turns a silently misapplied rename into a printed warning."""
    p = OUT_DIR / "overrides.json"
    return json.loads(p.read_text()) if p.exists() else {}


def _drop_echo(name: str, detail: str) -> str:
    """"Simulation testing" / "Simulation testing: simulating ..." -> "Simulating ..."."""
    head, sep, rest = detail.partition(": ")
    words = lambda x: {w for w in re.findall(r"[a-z]+", x.lower()) if w not in {"and", "the", "of", "for"}}
    h = words(head)
    if not sep or not h or len(h & words(name)) / len(h) < 0.6:
        return detail
    return rest[:1].upper() + rest[1:]


def refresh_moved(model: str | None = None) -> None:
    """Apply reviewer moves to the committed build, touching only the themes that
    gain or lose a talk. They get a new summary, approaches and lenses, and keep
    their name and tagline. A full build would re-describe every theme."""
    path = OUT_DIR / "insights.json"
    out = json.loads(path.read_text())
    model = model or out["model"]         # so all themes read alike
    recs = load_sessions()
    ids = [r["id"] for r in recs]
    themes = {th["id"]: th for th in out["themes"]}
    changed = set()
    for sid, t in load_overrides().get("moves", {}).items():
        old = out["sessions"].get(sid, {}).get("theme")
        if sid not in ids or int(t) not in themes or old is None:
            print(f"  ! override move skipped: {sid} -> {t}")
        elif old != int(t):
            out["sessions"][sid]["theme"] = int(t)
            changed |= {old, int(t)}
    if not changed:
        print("no moves to apply")
        return
    X = embed([cluster_text(r) for r in recs])
    lab = np.asarray([-1 if (t := out["sessions"].get(i, {}).get("theme")) is None else t for i in ids])
    if small := [t for t in changed if (lab == t).sum() < MIN_THEME]:
        raise SystemExit(f"themes {small} would have fewer than {MIN_THEME} talks")
    order = sorted(themes)
    C = np.stack([X[lab == t].mean(0) for t in order])
    C /= np.linalg.norm(C, axis=1, keepdims=True)
    with ThreadPoolExecutor(6) as pool:          # fills the label cache; the loop below reads it
        list(pool.map(lambda t: label_theme([r for r, x in zip(recs, lab) if x == t], model),
                      sorted(changed)))
    for t in sorted(changed):
        th, c = themes[t], C[order.index(t)]
        idx = np.where(lab == t)[0]
        ms = [recs[i] for i in idx]
        print(f"  re-describing theme {t} {th['name']} ({len(ms)} talks)")
        new = resolve_refs(label_theme(ms, model), ms)
        th.update({f: new[f] for f in ("summary", "approaches", "tensions", "lessons", "lenses", "misfits")})
        for a in th["approaches"]:
            a["detail"] = _drop_echo(a["name"], a["detail"])
        th["sessions"] = [ids[i] for i in idx[np.argsort(-(X[idx] @ c))]]
        mix: dict[str, int] = {}
        for r in ms:
            mix[r["conference_id"]] = mix.get(r["conference_id"], 0) + 1
        th["conference_mix"] = mix
        near = [order[j] for j in np.argsort(-(C @ c)) if order[j] != t]
        th["neighbors"] = near[:3]
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    (OUT_DIR / "themes.md").write_text(review_md(out, {r["id"]: r for r in conferences.load_all()}))
    print(f"wrote insights/insights.json: {len(changed)} of {len(themes)} themes refreshed")


# ---------------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--areas", type=int, default=AREAS, help="number of top-level areas")
    ap.add_argument("--sweep", action="store_true", help="score k=10..24 and stop")
    ap.add_argument("--model", help=f"default {INSIGHT_MODEL}; with --moves, the model that wrote the other themes")
    ap.add_argument("--recluster", action="store_true",
                    help="discard the current themes and cluster from scratch")
    ap.add_argument("--moves", action="store_true",
                    help="only apply reviewer moves, and re-describe the themes they touch")
    args = ap.parse_args()

    load_dotenv(ROOT / ".env")
    tracing.sync_env()                      # batch path never traces; see tracing.py
    if args.moves:
        refresh_moved(args.model)
        return
    args.model = args.model or INSIGHT_MODEL

    recs = load_sessions()
    X = embed([cluster_text(r) for r in recs])
    print(f"{len(recs)} sessions with abstracts, {X.shape[1]}-d")

    if args.sweep:
        for k in range(10, 25, 2):
            lab, _ = kmeans(X, k, restarts=15)
            sizes = sorted(np.bincount(lab).tolist(), reverse=True)
            print(f"  k={k:2d}  silhouette={silhouette(X, lab):.3f}  sizes={sizes}")
        return

    prior = None if args.recluster else previous_assignment()
    if prior:
        lab, C, area_of, n_new = keep_assignment(X, recs, *prior)
        print(f"kept {len(C)} existing themes; {n_new} talks new to the data joined "
              "their nearest theme (--recluster to start over)")
    else:
        lab, C, area_of = two_level(X, args.areas)
        print(f"clustered from scratch into {len(C)} themes")
    k = len(C)
    ov = load_overrides()
    ids = [r["id"] for r in recs]
    for sid, t in ov.get("moves", {}).items():       # reviewer: "this talk belongs there"
        if sid in ids and 0 <= int(t) < k:
            lab[ids.index(sid)] = int(t)
        else:
            print(f"  ! override move skipped: {sid} -> {t}")
    members = {t: [recs[i] for i in np.where(lab == t)[0]] for t in range(k)}

    # neighbours by centroid similarity: the "unexplored nearby" nudge
    sim = C @ C.T
    np.fill_diagonal(sim, -1)

    themes = []
    for t in range(k):
        ms = members[t]
        print(f"  labelling theme {t:2d} ({len(ms)} sessions)")
        raw = label_theme(ms, args.model)
        lab_ = resolve_refs(raw, ms)
        mix: dict[str, int] = {}
        for r in ms:
            mix[r["conference_id"]] = mix.get(r["conference_id"], 0) + 1
        # sessions ordered by closeness to the theme centre: the most typical first
        idx = np.where(lab == t)[0]
        typical = [recs[i]["id"] for i in idx[np.argsort(-(X[idx] @ C[t]))]]
        themes.append({
            "id": t, "area": int(area_of[t]),
            "name": lab_["name"], "tagline": lab_["tagline"], "summary": lab_["summary"],
            "approaches": lab_["approaches"], "tensions": lab_["tensions"],
            "lessons": lab_["lessons"], "lenses": lab_["lenses"],
            "misfits": lab_["misfits"],
            "sessions": typical,
            "conference_mix": mix,
            "neighbors": [int(j) for j in np.argsort(-sim[t])[:3]],
        })

    by_id = {r["id"]: r for r in conferences.load_all()}
    names = name_pass(themes, by_id, args.model)
    for th in themes:
        th["name"] = names["themes"].get(th["id"], th["name"])
        o = ov.get("themes", {}).get(str(th["id"]))
        if o and o.get("anchor") not in th["sessions"]:
            print(f"  ! override for theme {th['id']} skipped: anchor not in theme "
                  "(clusters changed; re-check insights/overrides.json)")
        elif o:
            th["name"] = o.get("name", th["name"])
            th["tagline"] = o.get("tagline", th["tagline"])
            if o.get("short"):
                th["short"] = o["short"]
            if o.get("name") or o.get("tagline"):
                th["reviewed"] = True
    for a, nm in ov.get("areas", {}).items():
        names["areas"][int(a)] = nm
    areas = [{"id": a, "name": names["areas"].get(a, f"Area {a}"),
              "themes": [th["id"] for th in themes if th["area"] == a]}
             for a in sorted({th["area"] for th in themes})]
    session_theme = {sid: th["id"] for th in themes for sid in th["sessions"]}
    companies: dict[str, list[str]] = {}
    session_meta = {}
    for sid, r in by_id.items():
        cos = sorted({c for s in r["speakers"] if (c := company_of(s.get("tagline")))})
        for c in cos:
            companies.setdefault(c, []).append(sid)
        session_meta[sid] = {"theme": session_theme.get(sid), "companies": cos}

    out = {
        "generated": time.strftime("%Y-%m-%d"),
        "model": args.model, "embed_model": EMBED_MODEL, "k": k, "seed": SEED,
        "conferences": {cid: c["name"] for cid, c in conferences.CONFERENCES.items()},
        "areas": areas,
        "themes": themes,
        "sessions": session_meta,
        "companies": dict(sorted(companies.items(), key=lambda kv: (-len(kv[1]), kv[0]))),
    }
    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / "insights.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    (OUT_DIR / "themes.md").write_text(review_md(out, by_id))
    print(f"wrote insights/insights.json and insights/themes.md "
          f"({len(themes)} themes, {len(companies)} companies)")


def review_md(out: dict, by_id: dict) -> str:
    """The themes laid out for a human pass: is each name right, does each
    session belong, are approaches and tensions supported by the talks cited?"""
    short = {"london-2026": "LDN", "boston-2026": "BOS", "sf-2026": "SF", "nyc-2026": "NYC"}
    t2 = lambda sid: f"{by_id[sid]['title']} ({short.get(by_id[sid]['conference_id'], '?')})"
    L = [f"# Theme review — {len(out['themes'])} themes, generated {out['generated']}",
         "", f"Model {out['model']}. Sessions listed most typical first; "
         "⚠ marks ones the model thinks don't belong.", ""]
    area_name = {a["id"]: a["name"] for a in out["areas"]}
    for th in sorted(out["themes"], key=lambda t: (t["area"], t["id"])):
        mix = ", ".join(f"{short.get(c, c)} {n}" for c, n in th["conference_mix"].items())
        near = ", ".join(out["themes"][j]["name"] for j in th["neighbors"])
        L += [f"## {th['id']}. {th['name']}  ·  {len(th['sessions'])} sessions ({mix})", "",
              f"Area: **{area_name[th['area']]}**", "",
              f"*{th['tagline']}*", "", th["summary"], "", f"Nearby: {near}", "",
              "**Sessions**"]
        mis = set(th["misfits"])
        L += [f"- {'⚠ ' if sid in mis else ''}{t2(sid)}" for sid in th["sessions"]]
        if th["approaches"]:
            L += ["", "**Approaches**"]
            L += [f"- **{a['name']}**: {a['detail']} — " + "; ".join(t2(s) for s in a["sessions"])
                  for a in th["approaches"]]
        if SHOW_TENSIONS_AND_LESSONS and th["tensions"]:
            L += ["", "**Tensions**"]
            for tn in th["tensions"]:
                L.append(f"- {tn['question']}")
                L += [f"  - {sd['position']} — " + "; ".join(t2(s) for s in sd["sessions"])
                      for sd in tn["sides"]]
        if SHOW_TENSIONS_AND_LESSONS and th["lessons"]:
            L += ["", "**Lessons**"]
            L += [f"- {ls['lesson']} — " + "; ".join(t2(s) for s in ls["sessions"])
                  for ls in th["lessons"]]
        L += ["", "**Lenses**",
              f"- Staff: {th['lenses']['staff']}",
              f"- Architect: {th['lenses']['architect']}",
              f"- Director: {th['lenses']['director']}", ""]
    top = list(out["companies"].items())[:25]
    L += ["## Companies (most sessions first)", "",
          ", ".join(f"{c} {len(s)}" for c, s in top), ""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
