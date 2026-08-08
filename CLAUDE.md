# Working in this repo

RAG pipeline over QCon AI Boston 2026 session data. See README.md for the full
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
- **Embeddings are asymmetric.** Documents use `RETRIEVAL_DOCUMENT`, queries use
  `RETRIEVAL_QUERY`. Mismatching them degrades retrieval with no error.
- **Truncated MRL dims are not unit-norm.** 1536-d vectors come back at norm
  ~0.69 and must be L2-normalized before hitting Chroma's cosine space.
- **Chroma `where` takes one top-level operator.** Multiple conditions need
  `{"$and": [...]}`.
- **Metadata filters must be applied to both retrievers**, not just the vector
  query — filter the BM25 corpus before scoring.
- **Every parsed field is nullable.** 18/52 sessions have no topics, 2 have no
  speaker. `parse_sessions.py` prints a coverage table; keep it that way rather
  than raising.

## Changing retrieval or chunking

Re-run `make index` (re-embeds; costs API calls), then `make eval-fast` to check
recall/MRR before and after. Exact metrics need no judge and are deterministic —
use them as the regression signal. RAGAS numbers vary with the judge model.

## Data flow

`fetch_sessions.py` → `sitemaps/boston-2026/*.html` (cached; safe to re-run)
→ `parse_sessions.py` → `sitemaps/boston-2026-sessions.jsonl` (committed)
→ `index_sessions.py` → `chunks.jsonl` + `chroma/` (both gitignored, rebuildable)

`search.py`/`answer.py` are the CLI path; `engine.py`/`server.py` are the UI path.
They deliberately duplicate a little retrieval logic — `engine.py` additionally
returns full introspection (per-retriever ranks, BM25 term contributions, RRF
arithmetic, near-misses) that the CLI does not need.
