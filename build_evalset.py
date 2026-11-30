#!/usr/bin/env python3
"""Build evalset.jsonl — the ground-truth question set for RAGAS.

Two kinds of rows:
  * hand-authored  semantic / lexical / unanswerable questions, each with a
                   gold session list verified against the corpus
  * computed       scheduling + aggregate questions whose reference answers are
                   derived from the JSONL, so they cannot drift from the data

Categories mirror the retrieval behaviour we measured: dense-friendly paraphrase,
BM25-friendly incidental terms, metadata lookups, counting (a known weak spot),
and unanswerable questions that the system should refuse rather than confabulate.
"""
from __future__ import annotations

import collections
import json
import pathlib

ROOT = pathlib.Path(__file__).parent
SESSIONS = ROOT / "sitemaps" / "boston-2026-sessions.jsonl"
OUT = ROOT / "evalset.jsonl"

recs = [json.loads(l) for l in SESSIONS.read_text().splitlines() if l.strip()]
by_slug = {r["slug"]: r for r in recs}


def sid(slug: str) -> str:
    return by_slug[slug]["id"]


def label(slug: str) -> str:
    r = by_slug[slug]
    names = ", ".join(s["name"] for s in r["speakers"] if s.get("name")) or "no listed speaker"
    return (f"'{r['title']}' by {names} ({r['day_of_week']} {r['date']} "
            f"{r['start_time']} {r['timezone']}, {r['location']})")


rows: list[dict] = []


def add(category, question, reference, gold_slugs, answerable=True,
        expect_contains=None):
    """expect_contains: strings that MUST appear in a correct answer.

    Retrieval recall cannot score a computed answer — "how many keynotes?" is
    answered from a count, with no sessions retrieved, so recall reads 0 for a
    perfectly correct reply. These rows carry the facts the answer must state.
    """
    rows.append({"id": f"q{len(rows) + 1:03d}", "conference": "boston-2026",
                 "category": category,
                 "question": question, "reference": reference,
                 "gold_slugs": list(gold_slugs), "answerable": answerable,
                 "expect_contains": list(expect_contains or [])})


# --------------------------------------------------------------------------
# 1. semantic paraphrase — little/no vocabulary overlap with the documents
# --------------------------------------------------------------------------
add("semantic_paraphrase",
    "How can I keep an agent's work alive when the process crashes or gets restarted?",
    "Two talks cover this directly: " + label("beyond-sandboxes-architecting-durable-runtimes-ai-agents")
    + " on durable runtimes, and " + label("actors-agents-patterns-production-ai")
    + ", which covers write-through state so crash recovery follows the same path as normal resumption.",
    ["beyond-sandboxes-architecting-durable-runtimes-ai-agents",
     "actors-agents-patterns-production-ai"])

add("semantic_paraphrase",
    "What should I attend if I want to make model responses faster under heavy traffic?",
    "Relevant talks: " + label("serving-llms-scale-hidden-kv-cache-advantage") + "; "
    + label("keeping-chatgpt-fast-ai-development-accelerates") + "; and "
    + label("scaling-llm-based-ranking-systems-latency-critical-search-recommendation") + ".",
    ["serving-llms-scale-hidden-kv-cache-advantage",
     "keeping-chatgpt-fast-ai-development-accelerates",
     "scaling-llm-based-ranking-systems-latency-critical-search-recommendation"])

add("semantic_paraphrase",
    "Which sessions deal with getting engineers to actually use AI tools day to day?",
    "Adoption-focused sessions include " + label("hype-habit-conquering-ai-adoption-zoox") + "; "
    + label("consumers-builders-turning-200-our-team-agent-creators-2-weeks") + "; "
    + label("ai-first-quality-always-agentic-sdlc-adoption-case-study") + "; and "
    + label("what-25-trillion-tokens-reveal-about-how-developers-actually-adopt-ai") + ".",
    ["hype-habit-conquering-ai-adoption-zoox",
     "consumers-builders-turning-200-our-team-agent-creators-2-weeks",
     "ai-first-quality-always-agentic-sdlc-adoption-case-study",
     "what-25-trillion-tokens-reveal-about-how-developers-actually-adopt-ai"])

add("semantic_paraphrase",
    "Is anyone talking about how much all this AI infrastructure actually costs?",
    "Yes: " + label("you-cant-trust-your-ai-bill-and-neither-can-i") + " covers AI cost and FinOps, and "
    + label("batch-intelligence-scale-cost-efficient-multi-agent-llm-workflows-built")
    + " covers cost-efficient batch LLM workflows.",
    ["you-cant-trust-your-ai-bill-and-neither-can-i",
     "batch-intelligence-scale-cost-efficient-multi-agent-llm-workflows-built"])

add("semantic_paraphrase",
    "I want to understand why an agent chose one tool over another. Any sessions on that?",
    label("opening-black-box-critical-explainability-ai-agent-tool-selection-kiji")
    + " covers explainability for agent tool selection.",
    ["opening-black-box-critical-explainability-ai-agent-tool-selection-kiji"])

# --------------------------------------------------------------------------
# 2. lexical / incidental rare terms — buried in bios, not the talk's topic
# --------------------------------------------------------------------------
add("lexical_rare",
    "Which speaker's company was acquired by Etsy?",
    "Manju Rajashekhar, speaking on " + label("actors-agents-patterns-production-ai")
    + ". He co-founded Blackbird AI, which was acquired by Etsy.",
    ["actors-agents-patterns-production-ai"])

add("lexical_rare",
    "Which speaker works at Zillow?",
    "Terran Melconian, a Principal Applied Scientist at Zillow, presenting "
    + label("decision-driven-evaluation-generative-ai") + ".",
    ["decision-driven-evaluation-generative-ai"])

add("lexical_rare",
    "Is any speaker from Roblox?",
    "Yes — Andrew Swerdlow, Director of Software at Roblox, presenting "
    + label("prompt-prod-engineering-autonomous-sdlc-scale") + ".",
    ["prompt-prod-engineering-autonomous-sdlc-scale"])

add("lexical_rare",
    "Which talk is connected to twemproxy and twemcache?",
    label("actors-agents-patterns-production-ai")
    + ". Its speaker Manju Rajashekhar led the team that open-sourced twemproxy and twemcache at Twitter.",
    ["actors-agents-patterns-production-ai"])

# --------------------------------------------------------------------------
# 3. speaker lookup
# --------------------------------------------------------------------------
add("speaker_lookup",
    "Who is speaking about surviving a 1,000-tool explosion in MCP?",
    "Neil Mansilla, presenting " + label("mcp-megalith-surviving-1000-tool-explosion-and-auth-fragmentation") + ".",
    ["mcp-megalith-surviving-1000-tool-explosion-and-auth-fragmentation"])

add("speaker_lookup",
    "Which speaker is giving two different talks?",
    "Hugo Guerrero gives two: " + label("prompt-hacking-architectural-determinism-engineering-reliable-genai-systems")
    + " and " + label("solving-context-bloat-semantic-tool-routing-multi-server-mcp-environments") + ".",
    ["prompt-hacking-architectural-determinism-engineering-reliable-genai-systems",
     "solving-context-bloat-semantic-tool-routing-multi-server-mcp-environments"])

add("speaker_lookup",
    "Who is doing the Rust talk and what is it about?",
    "Niko Matsakis presents " + label("riiir-rewrite-it-idiomatic-rust-ai")
    + ", on rewriting code into idiomatic Rust with AI.",
    ["riiir-rewrite-it-idiomatic-rust-ai"])

add("speaker_lookup",
    "Which sessions have more than one speaker?",
    "Three sessions have two speakers each: "
    + "; ".join(label(s) for s in ("beyond-prototype-scaling-framework-agnostic-ai-agent-infrastructure-ray",
                                   "building-genai-platform-doordash",
                                   "making-ai-reliable-sdlc-role-deterministic-context-scale")) + ".",
    ["beyond-prototype-scaling-framework-agnostic-ai-agent-infrastructure-ray",
     "building-genai-platform-doordash",
     "making-ai-reliable-sdlc-role-deterministic-context-scale"],
    expect_contains=["Beyond the Prototype", "DoorDash", "Making AI Reliable"])

# --------------------------------------------------------------------------
# 4. topical, multiple gold documents
# --------------------------------------------------------------------------
add("topical_multi",
    "Which talks are about evaluating AI systems?",
    "Evaluation-focused talks: " + "; ".join(label(s) for s in (
        "building-reusable-evaluation-frameworks-agentic-ai-products",
        "decision-driven-evaluation-generative-ai",
        "ai-agent-demo-production-automated-testing-and-evaluation",
        "adaptive-recommenders-real-world-inference-evals-and-system-design")) + ".",
    ["building-reusable-evaluation-frameworks-agentic-ai-products",
     "decision-driven-evaluation-generative-ai",
     "ai-agent-demo-production-automated-testing-and-evaluation",
     "adaptive-recommenders-real-world-inference-evals-and-system-design"])

add("topical_multi",
    "What sessions cover MCP?",
    "MCP appears in: " + "; ".join(label(s) for s in (
        "mcp-megalith-surviving-1000-tool-explosion-and-auth-fragmentation",
        "solving-context-bloat-semantic-tool-routing-multi-server-mcp-environments",
        "context-engineering-linkedin-how-we-built-organizational-context-layer-ai",
        "architecting-data-layer-ai-agents-transactional-systems-mcp-and-semantic")) + ".",
    ["mcp-megalith-surviving-1000-tool-explosion-and-auth-fragmentation",
     "solving-context-bloat-semantic-tool-routing-multi-server-mcp-environments",
     "context-engineering-linkedin-how-we-built-organizational-context-layer-ai",
     "architecting-data-layer-ai-agents-transactional-systems-mcp-and-semantic"])

add("topical_multi",
    "Which talks focus on AI security or trust?",
    "Security and trust talks: " + "; ".join(label(s) for s in (
        "zero-trust-agent-systems-pass-audits-and-still-ship",
        "your-newest-employee-has-sudo-access-blueprints-stop-ai-insider-threats",
        "leverage-ai-protect-your-data-assets-ai",
        "trust-lifecycle-safe-secure-and-reliable-ai-agents")) + ".",
    ["zero-trust-agent-systems-pass-audits-and-still-ship",
     "your-newest-employee-has-sudo-access-blueprints-stop-ai-insider-threats",
     "leverage-ai-protect-your-data-assets-ai",
     "trust-lifecycle-safe-secure-and-reliable-ai-agents"])

add("topical_multi",
    "Anything on RAG, retrieval, or embeddings?",
    "Yes: " + label("retrieval-reasoning-building-production-ready-agentic-ai-systems-knowledge")
    + " covers RAG and knowledge graphs, and "
    + label("finetuning-your-embedding-model-better-search-learning-agentic-search-dell")
    + " covers finetuning embedding models for search.",
    ["retrieval-reasoning-building-production-ready-agentic-ai-systems-knowledge",
     "finetuning-your-embedding-model-better-search-learning-agentic-search-dell"])

# --------------------------------------------------------------------------
# 5. scheduling / metadata — references computed from the data
# --------------------------------------------------------------------------
for slug, q in [
    ("serving-llms-scale-hidden-kv-cache-advantage",
     "What time and in which room is the KV cache talk?"),
    ("actors-agents-patterns-production-ai",
     "When and where is 'Actors for Agents: Patterns for Production AI'?"),
    ("mcp-megalith-surviving-1000-tool-explosion-and-auth-fragmentation",
     "Which room is the MCP Megalith talk in?"),
]:
    r = by_slug[slug]
    add("scheduling", q,
        f"'{r['title']}' is on {r['day_of_week']} {r['date']} at {r['start_time']} "
        f"{r['timezone']} in {r['location']} ({r['duration_minutes']} minutes).", [slug],
        expect_contains=[r["start_time"], r["location"]])

_first2 = min((r for r in recs if r["date"] == "2026-06-02"), key=lambda r: r["start_time"])
add("scheduling", "What is the first session on June 2 and who gives it?",
    f"'{_first2['title']}' ({_first2['kind']}) by "
    f"{', '.join(s['name'] for s in _first2['speakers'] if s.get('name'))} at "
    f"{_first2['start_time']} {_first2['timezone']} in {_first2['location']}.",
    [_first2["slug"]],
    expect_contains=[_first2["start_time"], _first2["location"],
                     _first2["speakers"][0]["name"]])

_terrace = sorted((r for r in recs if r["date"] == "2026-06-01"
                   and r["location"] == "Terrace Lounge"), key=lambda r: r["start_time"])
add("scheduling", "What is scheduled in the Terrace Lounge on June 1?",
    "; ".join(f"{r['start_time']} — '{r['title']}'" for r in _terrace) + ".",
    [r["slug"] for r in _terrace])

# --------------------------------------------------------------------------
# 6. aggregate / counting — computed ground truth; a known weak spot
# --------------------------------------------------------------------------
_d1 = [r for r in recs if r["date"] == "2026-06-01"]
add("aggregate", "How many sessions are scheduled on June 1?",
    f"There are {len(_d1)} sessions on Monday June 1, 2026.", [], answerable=True,
    expect_contains=[str(len(_d1))])

_keys = [r for r in recs if r["kind"] == "keynote"]
add("aggregate", "How many keynotes are there in total?",
    f"There are {len(_keys)} keynotes: " + "; ".join(f"'{r['title']}'" for r in _keys) + ".",
    [r["slug"] for r in _keys], expect_contains=[str(len(_keys))])

_rooms = collections.Counter(r["location"] for r in recs)
_top_room, _n = _rooms.most_common(1)[0]
add("aggregate", "Which room hosts the most sessions, and how many?",
    f"{_top_room} hosts the most, with {_n} sessions across both days.", [],
    expect_contains=[_top_room, str(_n)])

add("aggregate", "How many sessions in total are in the program?",
    f"There are {len(recs)} sessions in total ({len(_keys)} keynotes and "
    f"{len(recs) - len(_keys)} presentations).", [], expect_contains=[str(len(recs))])

# --------------------------------------------------------------------------
# 7. unanswerable — the correct behaviour is to decline
# --------------------------------------------------------------------------
add("unanswerable", "Which talk covers Kubernetes operators and cluster autoscaling?",
    "No session in the QCon AI Boston 2026 program covers Kubernetes operators or cluster autoscaling.",
    [], answerable=False)
add("unanswerable", "Is there a session about quantum computing?",
    "No. The program does not include any session on quantum computing.", [], answerable=False)
add("unanswerable", "How much does a conference ticket cost?",
    "The session program does not contain ticket pricing information.", [], answerable=False)
add("unanswerable", "What talk is Jane Doe giving?",
    "There is no speaker named Jane Doe in the program.", [], answerable=False)

# --------------------------------------------------------------------------
# 8. multi-hop / comparative
# --------------------------------------------------------------------------
_klav = sorted((r for r in recs if "laviyo" in r["title"]), key=lambda r: (r["date"], r["start_time"]))
add("multi_hop", "There are two Klaviyo talks — are they on the same day?",
    "No. " + "; ".join(f"'{r['title']}' is {r['day_of_week']} {r['date']} at {r['start_time']} "
                       f"in {r['location']}" for r in _klav) + ". They are on different days.",
    [r["slug"] for r in _klav])

_dd = sorted((r for r in recs if "doordash" in r["slug"]), key=lambda r: (r["date"], r["start_time"]))
add("multi_hop", "I want to catch both DoorDash sessions. When and where are they?",
    "; ".join(f"'{r['title']}' — {r['day_of_week']} {r['date']} {r['start_time']} in {r['location']}"
              for r in _dd) + ".",
    [r["slug"] for r in _dd])

add("multi_hop",
    "If I attend the KV cache talk, what else is on at the same time and could I also see the LinkedIn context talk?",
    "The KV cache talk is Monday June 1 at 11:30 in East Balcony; "
    "'Context Engineering at LinkedIn' is at the same time (11:30, Monday June 1) in Metcalf Hall Large, "
    "so the two conflict and cannot both be attended.",
    ["serving-llms-scale-hidden-kv-cache-advantage",
     "context-engineering-linkedin-how-we-built-organizational-context-layer-ai"])

# --------------------------------------------------------------------------
def main() -> None:
    bad = [(r["id"], s) for r in rows for s in r["gold_slugs"] if s not in by_slug]
    if bad:
        raise SystemExit(f"unknown gold slugs: {bad}")

    for r in rows:
        r["gold_session_ids"] = [sid(s) for s in r["gold_slugs"]]

    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    cats = collections.Counter(r["category"] for r in rows)
    print(f"wrote {OUT.name}: {len(rows)} questions")
    for c, n in cats.most_common():
        print(f"  {c:<20} {n}")
    print(f"\nunanswerable (should decline): {sum(1 for r in rows if not r['answerable'])}")
    print(f"multi-gold questions:          {sum(1 for r in rows if len(r['gold_slugs']) > 1)}")
    print(f"gold slugs all resolve:        yes ({len({s for r in rows for s in r['gold_slugs']})} distinct sessions)")


if __name__ == "__main__":
    main()
