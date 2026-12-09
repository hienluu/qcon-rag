#!/usr/bin/env python3
"""Evaluate Atlas answers (ask.py's landscape synthesis) on atlas_evalset.jsonl.

Three layers, cheapest first:

  1. structure   deterministic checks on every answer: citations that pointed
                 at nothing, approaches resting on one talk, how much of the
                 evidence the answer used, bridges, follow-ups, length.
  2. retrieval   did the 12 evidence talks contain the expected ones?
                 recall@12 and MRR, plus how many expected talks the answer
                 actually cited. Deterministic; the regression signal.
  3. judge       pairwise, per section: given the same question and the
                 abstracts of every talk either answer cites, which answer is
                 better on each criterion? Run in both orders; a win only
                 counts when the judge picks the same answer both times.
                 The judge is a different model family from the generator.

Then `label` writes a blind side-by-side sheet for a human, and `calibrate`
measures how often the judge agrees with those labels. Trust layer 3 only
after that agreement is checked.

  python eval_atlas.py run --tag glm-none
  python eval_atlas.py run --tag glm-think --set LLM_REASONING_EFFORT=
  python eval_atlas.py compare glm-none glm-think
  python eval_atlas.py label glm-none glm-think          # -> HTML sheet
  python eval_atlas.py calibrate glm-none glm-think --labels labels.json

Judge model: LLM_JUDGE_MODEL in .env, else --judge-model, else DeepSeek on the
same OpenAI-compatible endpoint.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import pathlib
import random
import re
import statistics
from collections import Counter
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).parent
EVALSET = ROOT / "atlas_evalset.jsonl"
OUT = ROOT / "eval_atlas"
RUNS, COMPARES = OUT / "runs", OUT / "compare"
DEFAULT_JUDGE = "momento/deepseek-ai/DeepSeek-V4-Pro"
ABSTRACT_CHARS = 1100              # same budget the generator saw
# The judge reasons even when answers are generated without it: with
# LLM_REASONING_EFFORT=none inherited, DeepSeek picked whichever answer it read
# first on most criteria. "" = the model's own default. LLM_JUDGE_REASONING_EFFORT overrides
# (read at call time, after .env is loaded).


def load_jsonl(p: pathlib.Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def sessions() -> dict:
    sys.path.insert(0, str(ROOT))
    from sitemaps import conferences
    return {r["id"]: r for r in conferences.load_all()}


# ===================================================================== run
def cmd_run(a) -> None:
    for kv in a.set or []:                         # e.g. LLM_REASONING_EFFORT=
        k, _, v = kv.partition("=")
        os.environ[k] = v
    import llm
    from ask import Asker, route
    from engine import RagEngine
    rows = load_jsonl(EVALSET)
    if a.ids:
        rows = [r for r in rows if r["id"] in a.ids]
    rows = rows[:a.limit] if a.limit else rows
    asker = Asker(RagEngine())
    RUNS.mkdir(parents=True, exist_ok=True)
    path = RUNS / f"{a.tag}.jsonl"
    meta = {"tag": a.tag, "llm": llm.describe(), "set": a.set or [],
            "reasoning_effort": os.environ.get("LLM_REASONING_EFFORT", ""),
            "when": time.strftime("%Y-%m-%d %H:%M")}
    out = []
    for i, row in enumerate(rows, 1):
        assert route(row["question"]) == "landscape", row["id"]
        t = time.perf_counter()
        try:
            ans = [e for e in asker.ask(row["question"], row["conference"], row["lens"])
                   if e["type"] == "answer"][-1]
            err = None
        except Exception as e:                     # one failure must not sink the run
            ans, err = None, f"{type(e).__name__}: {e}"[:300]
        out.append({"id": row["id"], "meta": meta, "answer": ans, "error": err})
        print(f"[{i:>2}/{len(rows)}] {time.perf_counter() - t:5.1f}s  {row['id']}"
              + (f"  ERROR {err}" if err else ""))
    path.write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in out))
    print(f"\nwrote {path.relative_to(ROOT)}\n")
    report(a.tag)


# ================================================================== layers 1+2
def _tk(ans: dict) -> str:
    """The answer's conclusion: "takeaway" now, "headline" in runs made before it."""
    return ans.get("takeaway") or ans["headline"]


def _words(s: str) -> int:
    return len(re.sub(r"\[[\d,\s\-–]+\]", "", s or "").split())


# word limits ask.py's prompt sets; answers over them are counted, not failed
LIMITS = {"takeaway": 30, "name": 6, "summary": 20, "relation_note": 25,
          "bridge_why": 25, "blind_q": 20, "blind_why": 30, "follow_up": 20}


def score(row: dict, ans: dict, by_id: dict) -> dict:
    """Structure (layer 1) and retrieval (layer 2) metrics for one answer."""
    ev = ans["evidence"]
    exp = row["expected"]
    cited = {s for ap in ans["approaches"] for s in ap["sessions"]} \
        | set(ans["blind_spot"].get("sessions", []))
    refs_per = [len(set(ap["sessions"])) for ap in ans["approaches"]]
    others = {"staff", "architect", "director"} - {row["lens"]}
    sec_chars = {
        "takeaway": len(_tk(ans)),
        "approaches": sum(len(ap["name"]) + len(ap.get("summary", "")) + len(ap["detail"])
                          for ap in ans["approaches"]),
        "bridges": sum(len(b["why"]) for b in ans.get("bridges", [])),
        "blind_spot": len(ans["blind_spot"].get("question", "")) + len(ans["blind_spot"].get("why", "")),
        "follow_ups": sum(len(f["question"]) for f in ans["follow_ups"]),
    }
    m = {
        "covered": ans["covered"],
        "covered_ok": ans["covered"] == row["covered"],
        "n_approaches": len(refs_per),
        "approaches_uncited": sum(1 for n in refs_per if n == 0),
        "approaches_single": sum(1 for n in refs_per if n == 1),
        "evidence_used": len(cited & set(ev)) / len(ev) if ev else None,
        "invalid_refs": ans.get("diagnostics", {}).get("invalid_refs"),
        "bridges": len(ans.get("bridges", [])),
        "bridges_rejected": ans.get("diagnostics", {}).get("bridges_rejected"),
        "blind_spot_cited": bool(ans["blind_spot"].get("sessions")),
        "follow_ups_ok": {f["lens"] for f in ans["follow_ups"]} == others,
        "chars": sum(sec_chars.values()),
        "chars_by_section": sec_chars,
        "latency_s": ans["latency_s"],
    }
    if "takeaway" in ans:                      # runs made after the scannable schema
        bs = ans["blind_spot"]
        texts = ([("takeaway", _tk(ans)), ("relation_note", ans.get("relation_note", "")),
                  ("blind_q", bs.get("question", "")), ("blind_why", bs.get("why", ""))]
                 + [("name", ap["name"]) for ap in ans["approaches"]]
                 + [("summary", ap.get("summary", "")) for ap in ans["approaches"]]
                 + [("bridge_why", b["why"]) for b in ans.get("bridges", [])]
                 + [("follow_up", f["question"]) for f in ans["follow_ups"]])
        over = [k for k, s in texts if _words(s) > LIMITS[k]]
        d = ans.get("diagnostics", {})
        m.update({
            "words": {"takeaway": _words(_tk(ans)),
                      "name": _mean([_words(ap["name"]) for ap in ans["approaches"]]),
                      "summary": _mean([_words(ap.get("summary", "")) for ap in ans["approaches"]])},
            "over_limit": over,
            "relation": ans.get("relation"),
            "quotes_kept": sum(len(ap.get("quotes", [])) for ap in ans["approaches"]),
            "quotes_rejected": d.get("quotes_rejected", 0),
            "approaches_unquoted": sum(1 for ap in ans["approaches"] if not ap.get("quotes")),
        })
    if exp:
        hit = [i for i, s in enumerate(ev, 1) if s in exp]
        m["recall@12"] = len(hit) / len(exp)
        m["mrr"] = 1 / hit[0] if hit else 0.0
        m["expected_cited"] = len(cited & set(exp)) / len(exp)
        m["missed"] = [by_id[s]["title"] for s in exp if s not in ev]
    return m


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return statistics.mean(xs) if xs else None


def report(tag: str) -> list[dict]:
    rows = {r["id"]: r for r in load_jsonl(EVALSET)}
    run = load_jsonl(RUNS / f"{tag}.jsonl")
    by_id = sessions()
    scored = []
    for o in run:
        if o["answer"] is None:
            continue
        scored.append({"id": o["id"], **score(rows[o["id"]], o["answer"], by_id)})
    errors = [o["id"] for o in run if o["answer"] is None]
    cov = [s for s in scored if rows[s["id"]]["covered"]]
    print(f"== {tag}   {run[0]['meta']['llm']}   reasoning_effort="
          f"{run[0]['meta']['reasoning_effort']!r}   {len(scored)} answers"
          + (f", {len(errors)} errors {errors}" if errors else ""))
    print("\nretrieval (layer 2)          ")
    print(f"  recall@12         {_mean([s['recall@12'] for s in cov]):.3f}")
    print(f"  MRR               {_mean([s['mrr'] for s in cov]):.3f}")
    print(f"  expected cited    {_mean([s['expected_cited'] for s in cov]):.3f}   "
          "(share of expected talks the answer itself cites)")
    print("\nstructure (layer 1)")
    tot = lambda k: sum(s[k] or 0 for s in scored)
    print(f"  covered flag right      {sum(s['covered_ok'] for s in scored)}/{len(scored)}"
          f"   wrong: {[s['id'] for s in scored if not s['covered_ok']]}")
    print(f"  approaches / answer     {_mean([s['n_approaches'] for s in cov]):.1f}"
          f"   single-talk: {tot('approaches_single')}   uncited: {tot('approaches_uncited')}")
    print(f"  evidence used           {_mean([s['evidence_used'] for s in cov]):.2f}"
          "   (share of the 12 evidence talks cited)")
    print(f"  invalid refs dropped    {tot('invalid_refs')}"
          f"   bridges rejected: {tot('bridges_rejected')}")
    print(f"  bridges / answer        {_mean([s['bridges'] for s in cov]):.1f}"
          f"   blind spot cited: {sum(s['blind_spot_cited'] for s in scored)}/{len(scored)}"
          f"   follow-ups right: {sum(s['follow_ups_ok'] for s in scored)}/{len(scored)}")
    secs = {k: _mean([s["chars_by_section"][k] for s in cov]) for k in cov[0]["chars_by_section"]}
    print(f"  chars / answer          {_mean([s['chars'] for s in cov]):.0f}   "
          + "  ".join(f"{k} {v:.0f}" for k, v in secs.items()))
    new = [s for s in cov if "words" in s]
    if new:
        print("\nscannability (word limits in ask.py's prompt)")
        print(f"  words           takeaway {_mean([s['words']['takeaway'] for s in new]):.0f} (<=30)"
              f"   name {_mean([s['words']['name'] for s in new]):.1f} (<=6)"
              f"   summary {_mean([s['words']['summary'] for s in new]):.1f} (<=20)")
        over = Counter(k for s in new for k in s["over_limit"])
        print(f"  over limit      {sum(over.values())} fields"
              + (f"   {dict(over.most_common())}" if over else ""))
        kept, rej = tot("quotes_kept"), tot("quotes_rejected")
        print(f"  quotes          kept {kept}   rejected {rej} ({rej / max(kept + rej, 1):.0%})"
              f"   approaches with no verified quote: {tot('approaches_unquoted')}")
        rel = Counter(s["relation"] for s in new if s.get("relation"))
        if rel:                                   # runs from before the relation note was dropped
            print(f"  relation        {dict(rel.most_common())}")
    print(f"  latency                 median {statistics.median(s['latency_s'] for s in scored):.1f}s"
          f"   max {max(s['latency_s'] for s in scored):.1f}s")
    weak = sorted(cov, key=lambda s: s["recall@12"])[:5]
    print("\nlowest retrieval recall")
    for s in weak:
        print(f"  {s['id']:<22} recall {s['recall@12']:.2f}  missed: "
              + "; ".join(t[:50] for t in s["missed"][:3]))
    return scored


def cmd_report(a) -> None:
    report(a.tag)


# ===================================================================== judge
CRITERIA = {
    "answers_question": "Does the headline directly answer what was asked, for this reader, "
                        "rather than summarising the topic?",
    "approaches": "Are the approaches genuinely distinct ways of tackling the problem, "
                  "each well grouped and accurately described?",
    "grounding": "Is every claim supported by the abstract of the talk it cites? "
                 "Penalise claims the cited abstract does not make, and results stated "
                 "as achieved when the abstract only promises them.",
    "bridges": "Do the bridges name a technique that really transfers to the reader's "
               "problem, rather than sharing a keyword? (No bridges beats weak ones.)",
    "blind_spot": "Is the blind-spot question non-obvious, supported by the cited talks, "
                  "and likely to change the reader's decision? A rephrasing of the "
                  "original question is poor.",
    "overall": "Which answer would this reader find more useful and insightful overall?",
}
_PICK = {"type": "object", "properties": {
    "reason": {"type": "string"}, "winner": {"type": "string", "enum": ["1", "2", "tie"]}},
    "required": ["reason", "winner"]}
JUDGE_SCHEMA = {
    "type": "object",
    "properties": {**{c: _PICK for c in CRITERIA},
                   "unsupported_1": {"type": "array", "items": {"type": "string"}},
                   "unsupported_2": {"type": "array", "items": {"type": "string"}}},
    "required": list(CRITERIA) + ["unsupported_1", "unsupported_2"],
}
JUDGE_PROMPT = """\
You are reviewing two answers produced for {reader} who asked:

  "{question}"

Both answers draw on talks from the 2026 QCon programs. The abstract of every
talk either answer cites is listed under TALKS; citations like [T3] refer to it.
Judge only against these abstracts, not your own knowledge.

For each criterion, give a one-sentence reason, then the winner ("1", "2" or
"tie"). Prefer "tie" when the difference is small. Length is not quality: a
shorter answer that says the same thing is better.

CRITERIA
{criteria}

Also list, for each answer, any specific claims NOT supported by the cited
abstract (unsupported_1, unsupported_2); quote the claim briefly. Empty lists
if none.

ANSWER 1
{a1}

ANSWER 2
{a2}

TALKS
{talks}
"""
READERS = {"staff": "a staff engineer (wants how it was built)",
           "architect": "a software architect (wants tradeoffs)",
           "director": "a director of engineering (wants the org view)"}


_INLINE = re.compile(r"\[(\d+(?:\s*[,–-]\s*\d+)*)\]")


def inline_ids(ans: dict) -> list[str]:
    """The numbering the generator saw: evidence, then bridge candidates."""
    return ans["evidence"] + ans.get("bridge_candidates", [])


def map_inline(text: str, ans: dict, fmt) -> str:
    """Rewrite the generator's own [3] / [2, 5] citations through fmt(session_id).
    Left as-is, they point at a numbering the reader (or judge) never sees."""
    ids = inline_ids(ans)

    def one(m):
        out = []
        for part in re.split(r"\s*,\s*", m.group(1)):
            lo, _, hi = re.split(r"(\s*[–-]\s*)", part)[0], None, None
            nums = [int(x) for x in re.findall(r"\d+", part)]
            if len(nums) == 2 and re.search(r"[–-]", part):
                nums = list(range(nums[0], nums[1] + 1))
            out += [fmt(ids[n - 1]) if 1 <= n <= len(ids) else f"[?{n}]" for n in nums]
        return " ".join(out)
    return _INLINE.sub(one, text)


def render(ans: dict, key: dict) -> str:
    """An answer as text, citations as [T#] keys shared by both answers."""
    c = lambda ss: " ".join(f"[T{key[s]}]" for s in ss) or "(no citations)"
    t = lambda text: map_inline(text, ans, lambda s: f"[T{key[s]}]")
    L = [f"covered: {ans['covered']}", f"HEADLINE: {t(_tk(ans))}"]
    if ans.get("relation_note"):
        L += [f"HOW THE APPROACHES FIT ({ans.get('relation')}): {t(ans['relation_note'])}"]
    L += ["APPROACHES:"]
    L += [f"  - {ap['name']}: " + (f"{ap['summary']} " if ap.get("summary") else "")
          + f"{t(ap['detail'])} {c(ap['sessions'])}" for ap in ans["approaches"]]
    L += ["BRIDGES (same problem, elsewhere in the program):"]
    L += [f"  - {c([b['session']])} {t(b['why'])}" for b in ans.get("bridges", [])] or ["  (none)"]
    bs = ans["blind_spot"]
    L += [f"BLIND SPOT: {t(bs.get('question', ''))} — {t(bs.get('why', ''))} {c(bs.get('sessions', []))}"]
    L += ["FOLLOW-UPS:"] + [f"  - ({f['lens']}) {t(f['question'])}" for f in ans["follow_ups"]]
    return "\n".join(L)


def cited_ids(ans: dict) -> list[str]:
    """Every talk the answer cites, in structured refs or inline in its text."""
    ids = [s for ap in ans["approaches"] for s in ap["sessions"]]
    ids += [b["session"] for b in ans.get("bridges", [])] + ans["blind_spot"].get("sessions", [])
    found: list[str] = []
    text = " ".join([_tk(ans), ans.get("relation_note", ""), ans["blind_spot"].get("question", ""),
                     ans["blind_spot"].get("why", "")]
                    + [ap["detail"] for ap in ans["approaches"]] + [b["why"] for b in ans.get("bridges", [])]
                    + [f["question"] for f in ans["follow_ups"]])
    map_inline(text, ans, lambda s: found.append(s) or "")
    return list(dict.fromkeys(ids + found))


def talk_block(n: int, r: dict) -> str:
    ab = (r.get("abstract") or "").strip()
    if len(ab) > ABSTRACT_CHARS:
        ab = ab[:ABSTRACT_CHARS].rsplit(" ", 1)[0] + " ..."
    from ask import _company           # the same speaker line the generator was shown
    who = "; ".join(s["name"] + (f" ({c})" if (c := _company(s.get("tagline"))) else "")
                    for s in r["speakers"] if s.get("name")) or "no speaker listed"
    return f"[T{n}] {r['title']} ({r['conference']}) — {who}\n    {ab}"


def judge_once(row, first, second, by_id, model) -> dict:
    import llm
    ids = list(dict.fromkeys(cited_ids(first) + cited_ids(second)))
    key = {s: i + 1 for i, s in enumerate(ids)}
    prompt = JUDGE_PROMPT.format(
        reader=READERS[row["lens"]], question=row["question"],
        criteria="\n".join(f"- {c}: {d}" for c, d in CRITERIA.items()),
        a1=render(first, key), a2=render(second, key),
        talks="\n\n".join(talk_block(key[s], by_id[s]) for s in ids))
    for attempt in range(3):
        try:
            return llm.generate(prompt, model=model, schema=JUDGE_SCHEMA, temperature=0.0,
                                reasoning_effort=os.environ.get("LLM_JUDGE_REASONING_EFFORT", "")).json()
        except Exception as e:
            if attempt == 2:
                raise
            print(f"  judge retry ({type(e).__name__})")
            time.sleep(5)


def judge_pair(row, a_ans, b_ans, by_id, model) -> dict:
    """Both orders. A criterion is won only if the judge agrees with itself."""
    j1 = judge_once(row, a_ans, b_ans, by_id, model)     # A is answer 1
    j2 = judge_once(row, b_ans, a_ans, by_id, model)     # B is answer 1
    res = {}
    for c in CRITERIA:
        v1 = {"1": "A", "2": "B"}.get(j1[c]["winner"], "tie")
        v2 = {"1": "B", "2": "A"}.get(j2[c]["winner"], "tie")
        res[c] = v1 if v1 == v2 else "tie"
        res[c + "_raw"] = [v1, v2]
    res["unsupported_A"] = j1["unsupported_1"] + j2["unsupported_2"]
    res["unsupported_B"] = j1["unsupported_2"] + j2["unsupported_1"]
    res["reasons"] = {c: [j1[c]["reason"], j2[c]["reason"]] for c in CRITERIA}
    return res


def judge_model(a) -> str:
    return a.judge_model or os.environ.get("LLM_JUDGE_MODEL") or DEFAULT_JUDGE


def cmd_compare(a) -> None:
    import llm
    rows = {r["id"]: r for r in load_jsonl(EVALSET)}
    A = {o["id"]: o for o in load_jsonl(RUNS / f"{a.a}.jsonl")}
    B = {o["id"]: o for o in load_jsonl(RUNS / f"{a.b}.jsonl")}
    model = judge_model(a)
    gen = {A[next(iter(A))]["meta"]["llm"], B[next(iter(B))]["meta"]["llm"]}
    if any(model in g for g in gen):
        print(f"! judge {model} also generated one of these runs; it may prefer its own answers")
    ids = [i for i in rows if i in A and i in B and A[i]["answer"] and B[i]["answer"]
           and rows[i]["covered"]]            # uncovered questions: layer 1 checks them
    ids = ids[:a.limit] if a.limit else ids
    by_id = sessions()
    print(f"judging {len(ids)} questions x 2 orders with {model} ({a.workers} at a time)")
    t = time.perf_counter()

    def one(i):
        r = judge_pair(rows[i], A[i]["answer"], B[i]["answer"], by_id, model)
        print(f"  {i:<22} overall={r['overall']}")
        return {"id": i, **r}

    with ThreadPoolExecutor(a.workers) as ex:
        res = list(ex.map(one, ids))
    COMPARES.mkdir(parents=True, exist_ok=True)
    path = COMPARES / f"{a.a}--vs--{a.b}.jsonl"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in res))
    print(f"\n{time.perf_counter() - t:.0f}s; wrote {path.relative_to(ROOT)}\n")
    summarize(a.a, a.b, res, model)


def summarize(ta, tb, res, model) -> None:
    print(f"== {ta} (A) vs {tb} (B), judge {model}, {len(res)} questions")
    print(f"{'criterion':<18} {'A wins':>7} {'B wins':>7} {'tie':>5}  {'judge flipped':>13}")
    for c in CRITERIA:
        w = [r[c] for r in res]
        flipped = sum(1 for r in res if r[c + "_raw"][0] != r[c + "_raw"][1])
        print(f"{c:<18} {w.count('A'):>7} {w.count('B'):>7} {w.count('tie'):>5}  {flipped:>13}")
    ua = sum(len(r["unsupported_A"]) for r in res) / 2
    ub = sum(len(r["unsupported_B"]) for r in res) / 2
    print(f"\nunsupported claims flagged per answer (avg of both orders): "
          f"A {ua / len(res):.2f}   B {ub / len(res):.2f}")
    print("'judge flipped' = the judge picked different answers in the two orders;"
          " those count as ties. Many flips mean the criterion is noise.")


def cmd_show(a) -> None:
    res = load_jsonl(COMPARES / f"{a.a}--vs--{a.b}.jsonl")
    summarize(a.a, a.b, res, "(stored)")


# ============================================================ label + calibrate
LABEL_CSS = """
:root{--bg:#f6f5f1;--fg:#1c1b18;--dim:#5f5c54;--card:#fff;--line:#dcd9d0;--accent:#1f5f8b}
@media (prefers-color-scheme: dark){:root{--bg:#141412;--fg:#ecebe6;--dim:#a8a59b;--card:#1c1c19;--line:#33332d;--accent:#7db4dc}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
main{max-width:1200px;margin:0 auto;padding:24px 16px 80px}
h1{font-size:22px} .q{border-top:1px solid var(--line);padding:24px 0}
.q h2{font-size:17px;margin:0 0 4px} .meta{color:var(--dim);font-size:13px;margin-bottom:12px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media (max-width:760px){.pair{grid-template-columns:1fr}}
.ans{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;font-size:14px}
.ans h3{margin:0 0 8px;font-size:14px;color:var(--dim)} .ans ul{padding-left:18px;margin:4px 0}
.cite{color:var(--dim);font-size:12px} .k{font-weight:600}
.pick{margin-top:12px;display:flex;gap:16px;flex-wrap:wrap;align-items:center}
.pick label{cursor:pointer} textarea{width:100%;margin-top:8px;background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:6px}
.bar{position:sticky;bottom:0;background:var(--bg);border-top:1px solid var(--line);padding:12px 16px;display:flex;gap:16px;align-items:center;justify-content:center}
button{background:var(--accent);color:#fff;border:0;border-radius:6px;padding:8px 16px;font-size:14px;cursor:pointer}
"""


def ans_html(ans: dict, by_id: dict) -> str:
    e = html.escape
    t = lambda ss: "".join(f"<div class=cite>· {e(by_id[s]['title'])}</div>" for s in ss)

    def x(text):            # inline [3] -> the talk's short title, so a reader can check it
        def short(s):
            t = by_id[s]["title"]
            head = t.split(":")[0]
            return (head if len(head) >= 12 else t)[:38]
        return re.sub(r"\x00(.*?)\x01", lambda m: f"<span class=cite>[{e(m.group(1))}]</span>",
                      e(map_inline(text, ans, lambda s: f"\x00{short(s)}\x01")))
    h = [f"<p class=k>{x(_tk(ans))}</p><div class=k>Approaches</div><ul>"]
    h += [f"<li><b>{e(ap['name'])}</b>: " + (f"<i>{e(ap['summary'])}</i> " if ap.get("summary") else "")
          + f"{x(ap['detail'])}{t(ap['sessions'])}</li>"
          for ap in ans["approaches"]]
    h += ["</ul><div class=k>Same problem, elsewhere</div><ul>"]
    h += [f"<li>{x(b['why'])}{t([b['session']])}</li>" for b in ans.get("bridges", [])] or ["<li>(none)</li>"]
    bs = ans["blind_spot"]
    h += [f"</ul><div class=k>You might not have asked</div><p>{x(bs.get('question', ''))} "
          f"<span class=cite>{x(bs.get('why', ''))}</span>{t(bs.get('sessions', []))}</p>"]
    h += ["<div class=k>From another seat</div><ul>"]
    h += [f"<li>({e(f['lens'])}) {x(f['question'])}</li>" for f in ans["follow_ups"]] + ["</ul>"]
    return "".join(h)


def cmd_label(a) -> None:
    rows = {r["id"]: r for r in load_jsonl(EVALSET)}
    A = {o["id"]: o for o in load_jsonl(RUNS / f"{a.a}.jsonl")}
    B = {o["id"]: o for o in load_jsonl(RUNS / f"{a.b}.jsonl")}
    ids = [i for i in rows if rows[i]["covered"] and A.get(i, {}).get("answer")
           and B.get(i, {}).get("answer")]
    rng = random.Random(a.seed)
    ids = rng.sample(ids, min(a.n, len(ids)))
    by_id = sessions()
    sides = {}
    blocks = []
    for n, i in enumerate(ids, 1):
        left_is_a = rng.random() < 0.5                 # blind: which side is which is hidden
        sides[i] = "A" if left_is_a else "B"
        L, R = (A[i], B[i]) if left_is_a else (B[i], A[i])
        r = rows[i]
        blocks.append(
            f"<section class=q data-id='{i}'><h2>{n}. {html.escape(r['question'])}</h2>"
            f"<div class=meta>reader: {r['lens']} · scope: {r['conference'] or 'all four programs'}</div>"
            f"<div class=pair><div class=ans><h3>Left</h3>{ans_html(L['answer'], by_id)}</div>"
            f"<div class=ans><h3>Right</h3>{ans_html(R['answer'], by_id)}</div></div>"
            "<div class=pick>Which is more useful to this reader? "
            + "".join(f"<label><input type=radio name='{i}' value='{v}'> {v}</label>"
                      for v in ("left", "right", "tie"))
            + "</div><textarea rows=2 placeholder='optional: what made the difference, or a wrong claim you spotted'></textarea></section>")
    payload = json.dumps({"a": a.a, "b": a.b, "left_is": sides})
    page = f"""<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Atlas answer labels</title>
<style>{LABEL_CSS}</style></head><body><main>
<h1>Which answer is better?</h1>
<p>{len(ids)} questions, two answers each, from two configurations of the Atlas. Sides are
shuffled and unnamed. Pick the one this reader would find more useful; "tie" when you can't
tell. When done, press <b>Download labels</b> and give the file to <code>eval_atlas.py calibrate</code>.</p>
{''.join(blocks)}
</main><div class=bar><span id=count></span><button id=dl>Download labels</button></div>
<script>
const META = {payload};
const count = () => document.getElementById('count').textContent =
  document.querySelectorAll('input[type=radio]:checked').length + ' / {len(ids)} labelled';
document.addEventListener('change', count); count();
document.getElementById('dl').onclick = () => {{
  const labels = {{}};
  document.querySelectorAll('section.q').forEach(s => {{
    const id = s.dataset.id, c = s.querySelector('input:checked');
    if (!c) return;
    const left = META.left_is[id], right = left === 'A' ? 'B' : 'A';
    labels[id] = {{pick: c.value === 'tie' ? 'tie' : (c.value === 'left' ? left : right),
                  note: s.querySelector('textarea').value}};
  }});
  const blob = new Blob([JSON.stringify({{a: META.a, b: META.b, labels}}, null, 1)], {{type: 'application/json'}});
  const u = URL.createObjectURL(blob), x = document.createElement('a');
  x.href = u; x.download = `labels-${{META.a}}--vs--${{META.b}}.json`; x.click();
}};
</script></body></html>"""
    OUT.mkdir(exist_ok=True)
    path = OUT / f"label-{a.a}--vs--{a.b}.html"
    path.write_text(page)
    print(f"wrote {path} ({len(ids)} pairs). Open it in a browser:\n  open {path}")


def cmd_calibrate(a) -> None:
    lab = json.loads(pathlib.Path(a.labels).read_text())
    if (lab["a"], lab["b"]) != (a.a, a.b):
        raise SystemExit(f"labels are for {lab['a']} vs {lab['b']}, not {a.a} vs {a.b}")
    res = {r["id"]: r for r in load_jsonl(COMPARES / f"{a.a}--vs--{a.b}.jsonl")}
    both = [i for i in lab["labels"] if i in res]
    if not both:
        raise SystemExit("no labelled question has a judge result; run compare first")
    agree = sum(lab["labels"][i]["pick"] == res[i]["overall"] for i in both)
    decisive = [i for i in both if lab["labels"][i]["pick"] != "tie" and res[i]["overall"] != "tie"]
    flips = sum(lab["labels"][i]["pick"] != res[i]["overall"] for i in decisive)
    you = [lab["labels"][i]["pick"] for i in both]
    print(f"{len(both)} labelled questions with a judge verdict")
    print(f"  exact agreement (A/B/tie)          {agree}/{len(both)} = {agree / len(both):.0%}")
    print(f"  opposite picks (both decisive)     {flips}/{len(decisive)}")
    print(f"  you:   A {you.count('A')}  B {you.count('B')}  tie {you.count('tie')}")
    j = [res[i]["overall"] for i in both]
    print(f"  judge: A {j.count('A')}  B {j.count('B')}  tie {j.count('tie')}")
    print("\ndisagreements:")
    for i in both:
        if lab["labels"][i]["pick"] != res[i]["overall"]:
            note = lab["labels"][i].get("note") or ""
            print(f"  {i:<22} you={lab['labels'][i]['pick']:<4} judge={res[i]['overall']:<4} {note[:90]}")
    print("\nRule of thumb: trust the judge for this comparison only if opposite picks are rare"
          " (0-1 of ~20). Ties on one side and a pick on the other are softer disagreements.")


# ====================================================================== main
def main() -> None:
    from dotenv import load_dotenv
    import tracing
    load_dotenv(ROOT / ".env")
    tracing.sync_env()                  # batch path never traces; see tracing.py
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run", help="answer every question; print layers 1+2")
    p.add_argument("--tag", required=True)
    p.add_argument("--set", action="append", metavar="KEY=VALUE",
                   help="override an env var for this run, e.g. LLM_REASONING_EFFORT=")
    p.add_argument("--ids", nargs="*")
    p.add_argument("--limit", type=int)
    p.set_defaults(fn=cmd_run)
    p = sub.add_parser("report", help="layers 1+2 for a stored run")
    p.add_argument("tag")
    p.set_defaults(fn=cmd_report)
    for name, fn, h in (("compare", cmd_compare, "pairwise judge of two runs (layer 3)"),
                        ("show", cmd_show, "summary of a stored comparison"),
                        ("label", cmd_label, "blind side-by-side HTML sheet for a human"),
                        ("calibrate", cmd_calibrate, "judge vs human agreement")):
        p = sub.add_parser(name, help=h)
        p.add_argument("a")
        p.add_argument("b")
        p.set_defaults(fn=fn)
        if name == "compare":
            p.add_argument("--judge-model")
            p.add_argument("--workers", type=int, default=4)
            p.add_argument("--limit", type=int)
        if name == "label":
            p.add_argument("-n", type=int, default=20)
            p.add_argument("--seed", type=int, default=7)
        if name == "calibrate":
            p.add_argument("--labels", required=True)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
