# Working in this repo

RAG pipeline over QCon 2026 session data — QCon London, QCon AI Boston, QCon SF and QCon AI NYC, one index. See README.md for the full
picture; this file covers things that are easy to get wrong.

## Environment

`uv` project, venv at `.venv`. Use `make <target>` (`make help` lists them) or
`.venv/bin/python <script>`. Extras: `ui` (FastAPI, LangSmith), `eval` (RAGAS).

**Do not loosen the langchain pins in `pyproject.toml`.** `ragas` 0.4.x imports a
module path removed in langchain-community 0.4, which forces the whole stack back
to the 0.3 line. Relaxing any one bound breaks `import ragas` at import time.

## Non-obvious invariants

- **`tracing.py` owns `LANGSMITH_TRACING`.** Only `server.py` calls
  `tracing.enable()`. Any new `load_dotenv()` call **must** be followed by
  `tracing.sync_env()`, or `.env` will silently re-enable tracing for batch runs.
- **Generation goes through `llm.py`; embeddings do not.** `LLM_BASE_URL` in
  `.env` switches all generation (answers, Atlas, theme building, the agent via
  LiteLLM) to an OpenAI-compatible endpoint; `LLM_PROVIDER=gemini` forces
  Gemini. Don't call `generate_content` directly in new code.
  `llm.py` also swaps company names the Momento models rewrite for stand-ins and back
  (`protect_names`/`restore_names`); any new path to a model must do the same.
- **Embeddings go through `embeddings.py`** (`CURRENT.embed_query`,
  `embed_documents`, `embed_for_clustering`). `EMBEDDING_BASE_URL` +
  `EMBEDDING_MODEL` in `.env` pick the model (now Qwen3-Embedding-8B at 1536);
  with neither, it is `gemini-embedding-001`. Changing it means `make index` and
  `make insights`, and `eval_nearest.py` to set `ask.NEAR_ENOUGH` again. The index is stamped with its model and a mismatch raises:
  never bypass that check, both models are 1536-d and would silently mis-rank.
- **Embeddings are asymmetric.** Gemini uses task types; Qwen needs an
  instruction on queries and nothing on documents. Mismatching them degrades
  retrieval with no error.
- **Shortened vectors may not be unit-norm** (Gemini 1536-d: ~0.69) and must be
  L2-normalized before hitting Chroma's cosine space; `embeddings.py` does it.
- **Chroma `where` takes one top-level operator.** Multiple conditions need
  `{"$and": [...]}`.
- **Metadata filters must be applied to both retrievers**, not just the vector
  query — filter the BM25 corpus before scoring.
- **Every parsed field is nullable.** Boston: 18/52 no topics, 2 no speaker.
  SF: 69/100 no topics, 8 no speaker, no bios at all.
  London: same layout as SF; 39/102 no topics, 11 no speaker (unconference,
  sponsored and registration-only slots), no bios. NYC: no topics, durations, tracks or bios. `parse_sessions.py` prints
  a coverage table; keep it that way rather than raising.
- **Employers live only in speaker titles** (`tagline`: "GTM @OpenAI, Previously
  @Pryon"). "Anyone from X?" goes to `sessions.speakers_by_company`, never to
  search, which is top-k and misses people. `company_answers.py` answers these and
  company rankings with no model: Momento-hosted models rewrite some company names
  (Baseten -> momento), even in tool arguments. Anything shown to a model should carry
  the title, not just the name.
- **Search by meaning barely sees names.** `sessions.is_person_question` sends "who is
  X?" to the exact lookup; a topic question that names a speaker gets that speaker's
  talks pinned into its evidence (`ask.py`).
- **Questions about the program itself need an exact tool** (`app/tools.py`), and
  the router (`ask._LOOKUP`) must send them there: topic search sees 12 talks and
  will answer as if it saw all 295. When a topic answer comes back uncovered,
  `Asker.ask` checks the exact tools before giving up. Add new question types to
  `facts_evalset.jsonl` and run `make eval-facts` (needs `make serve`).
- **Conferences share one index.** New metadata filters go in
  `engine.FILTER_FIELDS` (and `search.py`'s filter dict) so both retrievers get
  them. Structured queries with no conference span all events; weekdays are
  ambiguous across them and must raise, not guess. Conference names go through
  `sitemaps/conferences.resolve()`.
- **Eval rows are conference-scoped** (`conference` in `evalset.jsonl`). An
  "unanswerable" Boston question may be answerable from SF or NYC.

- **A visitor's text goes into a prompt only through `llm.quoted()`**, inside a `<question>` tag the
  prompt says not to obey. Shared links can carry any question, so an answer that repeats one
  reads as ours. After changing a prompt, run `make eval-injection`.

## Changing retrieval or chunking

Re-run `make index` (embeds only chunks not already in `embed_cache/`; a
changed chunk text or a new model means new API calls; free tier is 100
requests/min and the indexer waits out 429s), then `make eval-fast` to check
recall/MRR before and after. Exact metrics need no judge — use them as the
regression signal (Qwen's hosted vectors vary slightly between calls, enough to
move a score by ~0.01). `bench_embeddings.py --api` compares models. RAGAS numbers vary with the judge model;
the judge runs on `LLM_BASE_URL` and should not share a model family with the generator.

## Evaluating Atlas answers

`eval_atlas.py` scores ask.py's landscape answers on `atlas_evalset.jsonl`
(34 open questions across the four conferences, expected talks per question;
3 are deliberately outside the program and must come back `covered: false`).
Layers: structure checks and retrieval recall/MRR (deterministic), then a
pairwise judge on a *different model family* from the generator, run in both
orders. The judge is only trustworthy for a comparison after `label` +
`calibrate` shows it agrees with a human. Expected talks were drafted from
titles and are `"reviewed": false` until a human checks them.

Answers have word limits (takeaway 30, approach name 6, summary 20) and
per-approach quotes that `ask._verbatim` keeps only if they appear in the
cited abstract; the report's "scannability" block counts both. The quote
check proves the words exist in the abstract, not that they support the claim.

## Data flow

`sitemaps/conferences.py` registers each event. Per conference (`--conf X`, or
`make crawl parse` for all):
`fetch_sessions.py` → `sitemaps/<conf>/*.html` (cached; safe to re-run)
→ `parse_sessions.py` → `sitemaps/<conf>-sessions.jsonl` (committed)
→ `index_sessions.py` (all conferences) → `chunks.jsonl` + `chroma/` (gitignored)

`build_insights.py` (`make insights`) → `insights/insights.json` + `themes.md`
(committed): themes, approaches, companies. Tensions/lessons are generated but
hidden until quote-verified (`SHOW_TENSIONS_AND_LESSONS`). Reviewer edits live in
`insights/overrides.json` and are re-applied on every build; never hand-edit
`insights.json`. After moving talks between themes, run `build_insights.py --moves`:
it re-describes only the themes touched. Theme ids are stable only for the same data — adding a
conference re-clusters, and overrides are anchor-checked for that reason.

The front page's suggested questions are in `insights/starters.json`; their answers are
prepared by `make starters` and served without a model. A re-crawl, theme move or rebuild
makes them stale and the server stops using them: run it again and read the answers.

The UI is `static/atlas.html` at `/` (themes + asking, via `ask.py`) and the
glass-box `static/index.html` at `/explorer`. `ask.py` routes count/schedule
questions to the ADK agent (exact tools) and everything else to one structured
synthesis call; `router.py` picks: `DECISION_MODEL` if set (called at `/decisions`, not chat), else the regex in
`ask.route`, which is also the fallback when the model fails. Keep both working: `eval_router.py`.

`search.py`/`answer.py` are the CLI path; `engine.py`/`server.py` are the UI path.
They deliberately duplicate a little retrieval logic — `engine.py` additionally
returns full introspection (per-retriever ranks, BM25 term contributions, RRF
arithmetic, near-misses) that the CLI does not need.

`suggest.py` (`/api/suggest`) writes questions from what a visitor says is on their mind. That text is
private: don't print, save, cache or trace it (`tracing.off()`), and keep the endpoint a POST.

## Deploying (Cloud Run, for testers)

`make deploy-setup` once, then `make deploy`; `make feedback FROM=firestore`
reads what testers sent. `deploy/Dockerfile` is the Atlas image; the root
`Dockerfile` is the agents-cli scaffold for `app/` — don't conflate them.
The image bakes in `chroma/` and `chunks.jsonl` (gitignored), which is why
`.gcloudignore` exists: without it gcloud falls back to `.gitignore` and
uploads no index. Secrets go to Secret Manager from `.env`; never `COPY .env`.

`ATLAS_PUBLIC=1` (set in the image) turns on `public.py`: per-visitor and
daily limits on uncached questions (in-memory, per instance), a shared answer
cache, generic error text, and 404s for `/explorer` and its APIs. Feedback goes
to Firestore (`FEEDBACK_STORE=firestore`), else `feedback/feedback.jsonl`.
Each answered question is recorded there too (`atlas_questions` / `feedback/questions.jsonl`, read by
`make questions`), without IP or visitor id. The page POSTs to `/api/ask` to keep questions out of request
logs; the GET form is for the evals, whose `fresh=1` also skips the record.
`make serve-public` runs the same mode locally.
