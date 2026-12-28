# QCon Atlas and RAG Explorer

A RAG pipeline over four QCon 2026 programs in one index:
[QCon London](https://qconlondon.com) (102 sessions, March),
[QCon AI Boston](https://boston.qcon.ai) (52 sessions, June),
[QCon San Francisco](https://qconsf.com) (100 sessions, November) and
[QCon AI New York](https://newyork.qcon.ai) (41 sessions, December).

It has two web UIs on the same hybrid dense + BM25 retrieval:

- **QCon Atlas** (`/`) — browse the talks by theme and ask questions across all
  four conferences. Answers group the talks by approach, with citations and
  quotes from the abstracts. This is what gets deployed.
- **Explorer** (`/explorer`) — a glass box for engineers who want to *see how RAG
  works*: the query embedding, what each retriever ranked independently, the RRF
  arithmetic that merged them, what fell just outside top-k, and the exact
  prompt sent to the model. Local only.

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
| embeddings | `Qwen3-Embedding-8B` @ 1536d via `EMBEDDING_*` in `.env` (default without them: `gemini-embedding-001`) |
| generation | `DeepSeek-V4.1-Flash-1214`, or any OpenAI-compatible endpoint, via `LLM_*` in `.env` (default without them: `gemini-3.5-flash-lite`, and `gemini-3.5-flash` for Atlas answers) |
| vector store | Chroma (persistent, cosine) |
| lexical | BM25 (`rank-bm25`) |
| fusion | Reciprocal Rank Fusion, k=60 |
| API / UI | FastAPI + two dependency-free HTML pages |
| router agent | Google ADK — picks structured queries vs. semantic retrieval |
| evaluation | exact retrieval metrics + RAGAS (judge: `GLM-5.3-Flash`, on the same endpoint as `LLM_*`) |
| tracing | LangSmith — **UI only**, never during batch runs |

## Quickstart

From a fresh clone:

```bash
make setup                      # venv + deps + .env from template
$EDITOR .env                    # add GEMINI_API_KEY, or LLM_* and EMBEDDING_* for other endpoints
make index                      # builds chunks.jsonl + chroma/: a few embedding requests, under a minute
make serve                      # Atlas: http://127.0.0.1:8100, explorer: /explorer
```

`make help` lists every target.

**The search index is not in git.** `chunks.jsonl`, `chroma/` and
`embed_cache/` are build outputs (gitignored), so every new machine runs
`make index` once before `make serve`. Without it, `make serve` stops with
"No search index yet … Run: make index".

What a clone does contain: the parsed session data
(`sitemaps/<conf>-sessions.jsonl`) and the themes (`insights/insights.json`,
`themes.md`). So `make crawl parse` (re-download and re-parse the conference
pages) and `make insights` (re-cluster the themes) are optional.

### Moving to another machine

Rebuilt by the commands above: `.venv/`, `chunks.jsonl`, `chroma/`,
`embed_cache/`. Not in git and not rebuildable, so copy these yourself:

| What | Why | How |
|---|---|---|
| `.env` | API keys | privately (AirDrop, password manager), never through git |
| Human calibration labels (`labels-*.json` from the label page) | your own judgments for `eval_atlas.py calibrate` | copy the file; it lives wherever your browser saved it |
| `insights/.cache/` (optional) | cached theme embeddings and labels; without it `make insights` re-embeds and re-labels, and wording may change | copy the folder |
| `eval_atlas/runs/`, `eval_atlas/compare/` (optional) | past eval runs, the baselines to compare new runs against | copy the folders |
| `sitemaps/<conf>-2026/` (optional) | downloaded conference pages; `make crawl` refetches them | copy, or re-crawl |

## What the Atlas does

- **Themes** — 29 clusters of related talks, built offline by `make insights` and
  committed in `insights/`
- **Open questions** ("how are teams handling agent memory?") — one model call
  over the 12 best-matching talks: a takeaway, the distinct approaches, a question
  you might not have asked, and follow-ups for other roles. A quote is shown only if
  its words appear in the cited abstract
- **Lookup questions** ("how many keynotes are there?") — sent to the router
  agent, whose tools compute exact answers from the whole program

`ask.py` picks between the two with a regex, not a model call.

### Lookup questions

Questions about the program itself, rather than a topic, need every talk and not
the 12 best matches. These are answered by exact lookup:

| About | Examples |
|---|---|
| Companies | "Any speakers from OpenAI?" · "Which companies have the most speakers?" |
| People | "Who is Salina Wu?" (a near miss like "Selina Wu" finds the closest name) |
| Job titles | "Are there any CTOs speaking?" · "Any talks by founders?" |
| Counts | "How many keynotes are there?" |
| Schedule and rooms | "What is on in Ballroom A on Nov 17?" · "When and where is 'Actors for Agents'?" |
| Tracks and formats | "What tracks are at QCon London?" · "Any panels?" |
| Repeats | "Which speakers spoke at more than one conference?" · "Which talks were repeated across conferences?" |
| Several speakers | "Which talks have more than one speaker?" |
| Words mentioned | "How many talks mention Kubernetes?" · "Which talks mention MCP?" |

Good to know:

- **All four conferences are searched** unless the question names one or the reader
  picks one.
- **Employers come from speakers' job titles**, the only place the program lists them.
  Common company questions are answered without a model, so names can't be altered.
- **"Mention" means the title, topic tags or abstract.** Each row shows where the
  word appears. Symbols are ignored, so "C++" is searched as "C".
- **Some events publish less.** Boston and New York have no tracks, and New York has
  no topic tags.
- **If topic search finds nothing**, the exact lookups are tried before giving up.
- **Comparing conferences** ("What's new in New York compared to Boston?") has no
  exact tool yet. Atlas will answer, but treat claims that a subject is missing from
  one program with caution.

To support a new kind of question, extend `_LOOKUP` in `ask.py`, add a tool in
`app/tools.py` if none fits, and add an example to `facts_evalset.jsonl`.

## What the explorer shows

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
  conferences.py           registry: per-conference paths, id prefix, name aliases
  fetch_sessions.py        crawl --conf X -> <conf>/*.html (cached, skips existing)
  parse_sessions.py        HTML -> <conf>-sessions.jsonl + coverage report
  boston-ai-2026.xml       Boston source sitemap
  qconsf-sitemap.xml       SF source sitemap (presentation + keynote /nov2026/ URLs)
  qcon-ai-newyork-sitemap.xml  NYC source sitemap (/newyork2026/ URLs)
  qcon-london-2026.xml     London source sitemap (presentation + keynote /mar2026/ URLs;
                           it also lists 2023-2025, which are not crawled)
llm.py                     all text generation: Gemini or an OpenAI-compatible endpoint
embeddings.py              all embeddings: model choice, and the index/model check
index_sessions.py          render chunks -> embed (cached in embed_cache/) -> Chroma + chunks.jsonl
search.py                  hybrid search, CLI + importable
answer.py                  RAG vs full-context answering, with --compare
ask.py                     Atlas answers: routes a question to synthesis or to the agent
engine.py                  RagEngine: retrieval with full introspection (UI backend)
sessions.py                exact structured queries (filter / aggregate) — no model
app/agent.py               ADK router agent: picks structured vs semantic path
app/tools.py               the six tools the router chooses between
suggest.py                 front page: questions written from what a visitor says they are working on
starters.py                front page suggestions (insights/starters.json) and their prepared answers: make starters
router.py                  lookup or topic? DECISION_MODEL, with the rules in ask.py as fallback
eval_router.py             compares the rules and the decision models on router_evalset.jsonl
company_answers.py         company questions answered from the data, with no model
agent_runner.py            runs the agent in-process for the Atlas and the eval
build_insights.py          clusters talks into themes -> insights/
server.py                  FastAPI app
static/atlas.html          the Atlas UI at /, self-contained, no build step
static/index.html          the explorer UI at /explorer, likewise
public.py                  limits, answer cache and feedback storage when deployed
feedback.py                read testers' feedback
eval_injection.py          attacks in the question box, and genuine questions that must still work: make eval-injection
eval_nearest.py            how close the nearest talk is, for 40 questions the talks do and don't cover
questions.py               what visitors ask, and what the talks don't cover: make questions FROM=firestore
deploy/                    Cloud Run image, setup and deploy scripts
tracing.py                 LangSmith gate — see "Tracing" below
build_evalset.py           -> evalset.jsonl (33 questions, 8 categories)
eval_ragas.py              -> eval_results.jsonl + per-category metrics
atlas_evalset.jsonl        34 open Atlas questions with expected talks (3 outside the program)
eval_atlas.py              Atlas answer eval: structure, retrieval, pairwise judge, human calibration
facts_evalset.jsonl        30 lookup questions with facts the answer must include
eval_facts.py              asks them of the running app and checks those facts
bench_embeddings.py        compare embedding models on both eval sets
```

Derived artifacts (`chroma/`, `chunks.jsonl`, `embed_cache/`, `eval_results.jsonl`,
crawled HTML) are gitignored and rebuilt by `make index` / `make eval` / `make crawl`.

Everything needed to re-index stays on disk: the raw pages in `sitemaps/<conf>/`
(London also keeps its schedule page in `sitemaps/london-2026/schedule/`) and
the parsed records in `sitemaps/<conf>-sessions.jsonl`, which are committed.
Re-indexing reads only the parsed records; no re-crawl. Document vectors are
cached per model, dimension and task type in `embed_cache/`, so re-running
`make index` with the same model makes no API calls, only new or changed
chunks are embedded, and a different model gets its own cache file.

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

**Asymmetric embedding.** Queries and documents are embedded differently: task
types on Gemini, an instruction in front of the query on Qwen3. Mismatching them
degrades quality silently.

**Switchable embedding model.** Qwen3-Embedding-8B against `gemini-embedding-001`,
recall/MRR: 0.799/0.835 vs 0.814/0.890 on `make eval-fast`, 0.756/0.903 vs
0.743/0.892 on the Atlas questions; most gaps are within noise on sets this small
(`bench_embeddings.py --api`). The index records the model that built it, and
search refuses to run with a different one. Numbers elsewhere in this file were
measured with Gemini.

**Generation model.** `DeepSeek-V4.1-Flash-1214` replaced `GLM-5.3-Flash-Fast`
for speed: median 4.2 s against 9.4 s on the 34 Atlas questions, 2.1 s against
3.8 s on 12 count and schedule questions (both got all 12 right). Quality was
not measurably different: a Kimi-K3 judge preferred DeepSeek 13 to 7 with 11 ties,
but GLM against itself came out 11 to 6. Both ran with `LLM_REASONING_EFFORT=none`;
on GLM, `medium` and `high` took about 70% longer with no clear gain.

**Structured metadata is first-class.** `date`, `start_time`, `location`, `kind`
and `topics` are typed fields, filterable on both retrievers.

**Four conferences, one index.** Every record carries `conference_id`
(`london-2026` / `boston-2026` / `sf-2026` / `nyc-2026`) and IDs are prefixed
(`london2026/…`, `boston2026/…`, …).
`engine.FILTER_FIELDS` drives both the Chroma `where` and the BM25 pre-filter,
so a conference filter cannot reach only one retriever;
`tests/unit/test_conferences.py` checks that a Boston-scoped query returns no SF
chunk even when the query vector *is* an SF embedding. Questions that name no
conference are not silently merged: the agent breaks counts down per event, and
a bare weekday ("Monday") raises as ambiguous instead of picking one. The sites
use three page layouts (London shares SF's); `parse_sessions.py` detects which.

Boston-scoped metrics are unchanged on the CLI path (`search.py`, recall 0.763 /
MRR 0.832) because it builds BM25 over the filtered corpus. `engine.py` (UI and
agent) weights BM25 over every conference, so its scoped rankings *do* move as
events are added: recall/MRR 0.763/0.832 Boston-only, 0.792/0.843 with SF,
0.782/0.843 with NYC. With London added, CLI-path `make eval-fast` is
0.814/0.890, unchanged from before London. Agent mode with three events: recall 0.942, MRR 0.923,
answer_exact 1.000 (the table below predates SF and NYC).
Unscoped (Boston + SF), Boston questions lose MRR (0.832 → 0.691)
as SF talks compete — and one "unanswerable" question stops being unanswerable:
SF really does have Kubernetes autoscaling talks. Eval rows therefore carry a
`conference`; `--unscoped` ignores it to measure the cross-event effect.

**Counting is routed away from the model.** "How many talks on June 1?" returns
3 through top-k RAG and 18 through full context, against a true 26. A top-k
window cannot see the whole corpus, and LLMs miscount even when it all fits. The
ADK router sends counting, scheduling and enumeration to `sessions.py`, where the
answer is a `len()` — exact by construction. Run it with `--mode agent`.

### Known limitations

- **`TOP_K = 8` is unjustified.** It was a default, never swept. One eval question
  fails purely because its answers rank 9 and 12.
- **RRF scores are uncalibrated.** Top hits cluster within ~0.004 of each other,
  so results can be ranked but not thresholded.
- **Topics are sparse**: 18/52 Boston and 69/100 SF sessions have none, including
  all keynotes, so topic filtering cannot be a primary retrieval path.
- **SF pages carry no speaker bios** (only name + tagline; bios are on profile
  pages, not crawled), so SF sessions have no speaker chunks. Speaker names are
  still in every chunk header.
- **NYC pages publish no duration, topics, tracks or bios**; those stay null.
- **List items are dropped from Boston and SF abstracts** (17/52 and 34/94 have
  some): their extractors read only `<p>`. The NYC extractor keeps them.
- **Refusal scoring is keyword-based** and misses valid phrasings ("they do not
  store pricing"). Read unanswerable answers before trusting `refused` < 1.0.

## Evaluation

```bash
make eval-fast     # exact metrics only: recall@k, precision@k, MRR, refusal accuracy
make eval          # adds RAGAS: faithfulness, answer relevancy, context precision/recall
```

The RAGAS judge runs on `LLM_BASE_URL`, and its embeddings are the project's own
(`EMBEDDING_*`). Neither command needs `GEMINI_API_KEY` unless Gemini does your
embeddings or generation.

33 questions across 8 categories — semantic paraphrase, rare lexical terms,
speaker lookup, topical, scheduling, aggregate, multi-hop, and **unanswerable**
(where declining is the correct behaviour). Scheduling and aggregate reference
answers are *computed from the data*, so they cannot drift from the corpus.

Three answering modes, same model throughout, so any difference is the routing
rather than a model upgrade. Measured with `gemini-3.5-flash-lite` and Gemini
embeddings on the Boston program alone, so read it as a comparison of the modes,
not as current scores:

| metric | `rag` | `full` | `agent` |
|---|---|---|---|
| **answer_exact** (computed answers) | 0.250 | 0.875 | **1.000** |
| recall | 0.763 | 1.000\* | **0.952** |
| MRR | 0.832 | 0.153 | **0.962** |
| refusal accuracy | 4/4 | 4/4 | **4/4** |
| latency (mean) | 1.08 s | 0.99 s | 1.94 s |

\* `full` recall is trivially 1.000 — every session is in context, so gold is
always "retrieved". Its MRR of 0.153 shows the gold documents are buried.

`answer_exact` checks that a computed answer states the right fact, because
**recall cannot score a count**: the agent answers "26 sessions" without
retrieving anything, so recall reads 0 for a correct reply. Numeric expectations
are matched with years and clock times stripped — a naive substring check scored
wrong answers as correct, matching `"26"` inside `"2026"` and `"13"` inside
`"13:20"`.

`precision` (0.192 overall) is low by construction — k is fixed at 8 while most
questions have 1–2 gold documents. It measures the choice of k, not quality; MRR
is the meaningful ranking signal.

**Faithfulness measures groundedness, not correctness.** In `rag` mode the
aggregate questions score 0.952 faithful while answering 3 instead of 26 — the
three sessions it listed really were in its context. It was faithfully wrong.
Score the agent against the text its tools actually returned, not a
reconstruction: doing so moved overall faithfulness from 0.687 to 0.917, and
aggregate from 0.000 to 1.000, with no change to the agent itself.

**Validate your judge.** `gemini-3.5-flash-lite` scored context precision at
**0.083** on contexts that plainly contained the answer; `gemini-2.5-flash`
scored the same rows **1.0**. The judge is part of the measurement apparatus.
`GLM-5.3-Flash` was checked on eight cases with known answers (correct, invented,
and wrong context) and scored the clear ones as expected, as did `GLM-5.4` at ten
times the price. Scores from different judges are not comparable. Override with
`--judge`, and keep it from a different model family than the answers.

### Evaluating Atlas answers

`eval_atlas.py` runs 34 open questions through the Atlas, three of them outside
the program. To compare two settings:

```bash
.venv/bin/python eval_atlas.py run --tag before
.venv/bin/python eval_atlas.py run --tag after --set LLM_MODEL=<model id>   # this run only; .env is untouched
.venv/bin/python eval_atlas.py compare before after --judge-model <model id>
```

`run` prints exact checks: retrieval, citations, quotes, word limits, latency.
`compare` has a model judge each pair in both orders; an answer wins only if it
is picked both times. Before believing a result:

- **Use a judge from a different model family** than either answer's model.
- **Measure chance first.** Run one setting twice and compare it with itself. In
  one such test (31 questions) identical settings still scored 11 wins to 8.
- **Check the judge against people.** `label` makes a blind rating sheet and
  `calibrate` reports how often the judge agrees with it.
- **Mind the endpoint's concurrency limit.** `--workers` sets parallel judge calls
  (default 4). A deployed Atlas using the same account shares that limit.

### Evaluating lookup answers

`make eval-facts` asks the running app (`make serve`) the questions in
`facts_evalset.jsonl` and checks that each answer contains the expected facts. No
judge model is involved. Update the expected facts when a program changes.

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

Python ≥ 3.13, [uv](https://docs.astral.sh/uv/), and a Gemini API key (or OpenAI-compatible endpoints for both generation and embeddings).
Optional extras: `ui` (FastAPI + LangSmith), `eval` (RAGAS — note the pinned
langchain 0.3 stack, explained in `pyproject.toml`).

## Deploying for testers

The Atlas runs on Cloud Run as a public, rate-limited service with an in-app
feedback form (stored in Firestore):

```
make deploy-setup            # once: APIs, Artifact Registry, Firestore, service account, secrets from .env
make deploy                  # build on Cloud Build, deploy, print the URL
make feedback FROM=firestore # read what testers sent
```

**`make deploy` ships the model settings in your `.env`** (`LLM_*`, `EMBEDDING_*`, `DECISION_*`),
so a model you are only trying out locally goes live too. Check `LLM_MODEL` first.
API keys are different: they live in Secret Manager and change only when you run
`make deploy-setup`.

**One instance is always running** (`--min-instances 1` in `deploy/deploy.sh`), and is billed
even when nobody visits. With 0, Cloud Run stops idle instances and the next visitor waits
for a new one to start: 28 s for the front page, measured once. To save money in a quiet
period, change it for now (the next `make deploy` sets it back to 1):

```
gcloud run services update qcon-atlas --region us-west1 --min-instances 0
```

To roll back, list the revisions and send traffic to an earlier one:

```
gcloud run revisions list --service qcon-atlas --region us-west1
gcloud run services update-traffic qcon-atlas --region us-west1 --to-revisions <revision>=100
```

Traffic then stays on that revision, even after a new deploy, until you run
`update-traffic` with `--to-latest`.

Questions asked on the deployed site are traced to LangSmith (project
`qcon-atlas-testers`) when its key is set, so tell testers they are logged.

Settings (project, region, limits) are in `deploy/config.sh` and can be
overridden from the environment, e.g. `ASK_PER_HOUR=30 make deploy`.

`make deploy` bakes the local search index into the image, so run
`make index` first on a fresh clone (the script checks). Reading feedback
from Firestore uses your Google login from Python, which needs a one-time
`gcloud auth application-default login`.
