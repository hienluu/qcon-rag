# QCon RAG Explorer

A glass-box RAG pipeline over the [QCon AI Boston 2026](https://boston.qcon.ai)
program — 52 sessions, hybrid dense + BM25 retrieval, and a web UI that exposes
every stage instead of hiding it behind an answer box.

Built for an audience of engineers who want to *see how RAG works*: the query
embedding, what each retriever ranked independently, the RRF arithmetic that
merged them, what fell just outside top-k, and the exact prompt sent to the model.

```
┌────────┐   ┌────────┐   ┌──────────────┐   ┌─────────┐   ┌──────────┐
│ crawl  │──▶│ parse  │──▶│ chunk + embed│──▶│ retrieve│──▶│ generate │
│  HTML  │   │ JSONL  │   │ Chroma + BM25│   │  RRF    │   │  cited   │
└────────┘   └────────┘   └──────────────┘   └─────────┘   └──────────┘
                                                   ▲
                                          evaluation harness
                                       (exact metrics + RAGAS)
```

## Stack

| concern | choice |
|---|---|
| embeddings | `gemini-embedding-001` @ 1536d (MRL-truncated, L2-normalized) |
| generation | `gemini-3.5-flash-lite` |
| vector store | Chroma (persistent, cosine) |
| lexical | BM25 (`rank-bm25`) |
| fusion | Reciprocal Rank Fusion, k=60 |
| API / UI | FastAPI + a single dependency-free HTML page |
| evaluation | exact retrieval metrics + RAGAS (judge: `gemini-2.5-flash`) |
| tracing | LangSmith — **UI only**, never during batch runs |

## Quickstart

```bash
make setup                      # venv + deps + .env from template
$EDITOR .env                    # add GEMINI_API_KEY
make crawl parse index          # ~1 min of crawling, then one embedding pass
make serve                      # http://127.0.0.1:8100
```

`make help` lists every target.

A clone contains the parsed session data (`sitemaps/boston-2026-sessions.jsonl`),
so `make crawl parse` is optional — `make index` alone is enough to get running.

## What the UI shows

- **Pipeline strip** — per-stage timings (embedding dominates at ~330 ms; BM25 is ~1 ms)
- **Side-by-side retrievers** — dense and BM25 ranked *independently*, before fusion,
  with per-term BM25 arithmetic (`twemproxy: idf=4.263 tf=1 → 4.561`)
- **RRF fusion table** — the sum written out per row: `1/(60+6) + 1/(60+1) = 0.03154`
- **Near-misses** — rows just outside top-k, labelled `cut at k=8`
- **Live knobs** — retriever mode (hybrid / dense-only / BM25-only), top-k, RRF k, day/type filters
- **The exact prompt**, the literal chunk text, and citations back to qcon.ai

Preset queries each demonstrate one measured behaviour:

| query | teaches |
|---|---|
| `twemproxy` | BM25 wins — dense ranks it 6th, BM25 1st |
| `keeping models responsive under heavy load` | dense wins — no shared vocabulary |
| `Is anyone talking about how much all this AI infrastructure actually costs?` | near-miss — gold at rank 9 and 12, outside k=8 |
| `how many talks are on June 1` | RAG's honest failure on counting |

## Layout

```
sitemaps/
  fetch_sessions.py        crawl -> boston-2026/*.html (cached, skips existing)
  parse_sessions.py        HTML -> boston-2026-sessions.jsonl + coverage report
  boston-ai-2026.xml       source sitemap
index_sessions.py          render chunks -> embed -> Chroma + chunks.jsonl
search.py                  hybrid search, CLI + importable
answer.py                  RAG vs full-context answering, with --compare
engine.py                  RagEngine: retrieval with full introspection (UI backend)
server.py                  FastAPI app
static/index.html          the UI, self-contained, no build step
tracing.py                 LangSmith gate — see "Tracing" below
build_evalset.py           -> evalset.jsonl (33 questions, 8 categories)
eval_ragas.py              -> eval_results.jsonl + per-category metrics
```

Derived artifacts (`chroma/`, `chunks.jsonl`, `eval_results.jsonl`, crawled HTML)
are gitignored and rebuilt by `make index` / `make eval` / `make crawl`.

## Design notes

Decisions here were measured rather than assumed; the numbers are reproducible
with `make eval`.

**One chunk per session.** The median session is ~690 tokens — already
chunk-sized. A character splitter would slice mid-abstract for no benefit. Only
abstracts past 3000 chars are split, on paragraph boundaries.

**Speaker bios are separate chunks.** They answer different questions, and
merging them into abstracts buries their distinctive terms. Measured: `etsy`,
appearing once in a bio, ranks **45th of 107** under dense retrieval and **1st**
under BM25.

**Hybrid, because the failure modes are complementary.** Dense handles paraphrase
with no shared vocabulary; BM25 handles rare terms that are incidental to a
document's topic. RRF fuses on rank, so the two need no score calibration —
dense cosine (~0.59) and BM25 (~4.56) are not comparable quantities.

**Asymmetric embedding.** Documents indexed with `RETRIEVAL_DOCUMENT`, queries
with `RETRIEVAL_QUERY`. Mismatching them degrades quality silently.

**Structured metadata is first-class.** `date`, `start_time`, `location`, `kind`
and `topics` are typed fields, filterable on both retrievers.

### Known limitations

- **Counting and ordering questions are wrong.** "How many talks on June 1?"
  returns 3 (RAG) or 18 (full-context) against a true 26. Top-k cannot see the
  whole corpus, and LLMs miscount even when it is all in context. These should be
  routed to a metadata query instead of the model — **not yet implemented**.
- **`TOP_K = 8` is unjustified.** It was a default, never swept. One eval question
  fails purely because its answers rank 9 and 12.
- **RRF scores are uncalibrated.** Top hits cluster within ~0.004 of each other,
  so results can be ranked but not thresholded.
- **18 of 52 sessions have no topics**, including all keynotes, so topic filtering
  cannot be a primary retrieval path.

## Evaluation

```bash
make eval-fast     # exact metrics only: recall@k, precision@k, MRR, refusal accuracy
make eval          # adds RAGAS: faithfulness, answer relevancy, context precision/recall
```

33 questions across 8 categories — semantic paraphrase, rare lexical terms,
speaker lookup, topical, scheduling, aggregate, multi-hop, and **unanswerable**
(where declining is the correct behaviour). Scheduling and aggregate reference
answers are *computed from the data*, so they cannot drift from the corpus.

Current results (RAG mode):

| category | n | recall | mrr | faithfulness |
|---|---|---|---|---|
| lexical_rare | 4 | 1.000 | 1.000 | 0.875 |
| multi_hop | 3 | 1.000 | 1.000 | 0.974 |
| topical_multi | 4 | 0.812 | 1.000 | 0.980 |
| scheduling | 5 | 0.800 | 0.700 | 0.867 |
| semantic_paraphrase | 5 | 0.583 | 0.800 | 0.894 |
| speaker_lookup | 4 | 0.583 | 0.531 | 0.964 |
| aggregate | 4 | 0.333 | 1.000 | 0.944 |
| unanswerable | 4 | — | — | 1.000 |
| **overall** | 33 | 0.763 | 0.832 | 0.933 |

Refusal accuracy on unanswerable questions: **4/4**.

`precision` (0.192 overall) is low by construction — k is fixed at 8 while most
questions have 1–2 gold documents. It measures the choice of k, not quality; MRR
is the meaningful ranking signal.

**Validate your judge.** `gemini-3.5-flash-lite` scored context precision at
**0.083** on contexts that plainly contained the answer; `gemini-2.5-flash`
scored the same rows **1.0**. The judge is part of the measurement apparatus.
Override with `--judge`.

## Tracing

LangSmith tracing is enabled **only while users interact with the web UI**.
Batch runs — CLI scripts and the eval harness — never trace, because a single
eval run would push hundreds of judge calls into the project.

Set `LANGSMITH_API_KEY` in `.env` and start the server:

```
[tracing] LangSmith enabled -> project 'qcon-rag'
```

A trace mirrors the pipeline:

```
rag.retrieve                (chain)
├── embed_query             (embedding)
├── dense_search            (retriever)
├── bm25_search             (retriever)
└── rrf_fuse                (chain)
generate_answer             (chain)
└── ChatGoogleGenerativeAI  (llm)        via langsmith wrap_gemini, token usage included
```

Three mechanisms keep batch runs out of it, all in `tracing.py`:

1. only `server.py` calls `tracing.enable()`
2. every `load_dotenv()` is followed by `tracing.sync_env()`, which re-asserts the
   flag — dotenv would otherwise reintroduce `LANGSMITH_TRACING` from `.env`
3. `enable()` forces the flag off on entry and turns it on only after validating
   the key against the API, so a bad key disables tracing cleanly at startup
   instead of failing every request

Verified empirically with a working key: all five batch paths produced **0** runs;
the server path produced **7**.

## Requirements

Python ≥ 3.13, [uv](https://docs.astral.sh/uv/), and a Gemini API key.
Optional extras: `ui` (FastAPI + LangSmith), `eval` (RAGAS — note the pinned
langchain 0.3 stack, explained in `pyproject.toml`).
