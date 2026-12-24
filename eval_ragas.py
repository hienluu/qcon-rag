#!/usr/bin/env python3
"""Evaluate the RAG pipeline against evalset.jsonl.

Reports two families of numbers:

  exact      computed from gold_session_ids — recall@k, precision@k, MRR, and
             refusal accuracy on unanswerable questions. No judge, no variance.
  ragas      LLM-judged — faithfulness, answer relevancy, context precision,
             context recall. The judge runs on LLM_BASE_URL (see JUDGE_MODEL).

  python eval_ragas.py --limit 4                 # smoke test the plumbing
  python eval_ragas.py --mode rag --no-ragas     # exact metrics only, free/fast
  python eval_ragas.py --mode full               # baseline comparison
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import pathlib
import re
import warnings

from dotenv import load_dotenv

import embeddings

warnings.filterwarnings("ignore", category=DeprecationWarning)

# Batch evaluation must never trace: ragas drives langchain, which auto-traces
# whenever LANGSMITH_TRACING is truthy, and a single run would push hundreds of
# judge calls into LangSmith. sync_env() hard-sets the flag off (setdefault was
# not enough — an exported shell variable would have won).
import tracing  # noqa: E402
tracing.sync_env()
os.environ["LANGCHAIN_TRACING_V2"] = "false"

# The judge must be a capable model (gemini-3.5-flash-lite once scored context
# precision at 0.0 on contexts that plainly support the reference), and from a
# different family than the model writing the answers, or it may favor its own.
JUDGE_MODEL = "momento/zai-org/GLM-5.3-Flash"

ROOT = pathlib.Path(__file__).parent
EVALSET = ROOT / "evalset.jsonl"
RESULTS = ROOT / "eval_results.jsonl"

REFUSAL_MARKERS = ("does not", "no session", "not contain", "cannot find", "no talk",
                   "there is no", "not in the", "does not appear", "no speaker",
                   "not include", "unable to", "no information",
                   "don't have", "do not have")


def load_rows(limit: int | None, categories: list[str] | None) -> list[dict]:
    rows = [json.loads(l) for l in EVALSET.read_text().splitlines() if l.strip()]
    if categories:
        rows = [r for r in rows if r["category"] in categories]
    return rows[:limit] if limit else rows


# --------------------------------------------------------------------------
# exact metrics
# --------------------------------------------------------------------------
_TIME_RE = re.compile(r"\b\d{1,2}:\d{2}\b")
_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")


def _norm(s: str) -> str:
    """Lowercase, drop markdown, and unpad times so '09:00' matches '9:00 AM'."""
    s = re.sub(r"[*_`]", "", s or "").lower()
    return re.sub(r"\b0(\d:\d\d)", r"\1", s)


def _answer_has(answer: str, want: str) -> bool:
    """Does the answer actually state this fact?

    Substring matching on bare numbers gives false positives that invert the
    result: "26" matches inside "2026", and "13" matches inside "13:20". Both
    scored wrong answers as correct. So a numeric expectation is matched only
    against text with years and clock times removed, and never inside a longer
    number.
    """
    a, w = _norm(answer), _norm(want)
    if _TIME_RE.fullmatch(w):
        return w in a
    if w.isdigit():
        stripped = _YEAR_RE.sub(" ", _TIME_RE.sub(" ", a))
        return re.search(rf"(?<!\d){re.escape(w)}(?!\d)", stripped) is not None
    return w in a


def exact_metrics(row: dict, retrieved_ids: list[str], answer: str) -> dict:
    gold = set(row["gold_session_ids"])
    got = list(dict.fromkeys(retrieved_ids))
    m: dict[str, float | None] = {}
    if gold:
        hit = gold & set(got)
        m["recall"] = len(hit) / len(gold)
        m["precision"] = len(hit) / len(got) if got else 0.0
        rank = next((i for i, s in enumerate(got, 1) if s in gold), None)
        m["mrr"] = 1.0 / rank if rank else 0.0
    else:
        m["recall"] = m["precision"] = m["mrr"] = None
    if not row["answerable"]:
        low = answer.lower()
        m["refused"] = float(any(k in low for k in REFUSAL_MARKERS))
    else:
        m["refused"] = None

    # Correctness for computed answers. Recall cannot score these: a correct
    # count is produced without retrieving anything, so recall reads 0 for a
    # right answer. Every listed fact must appear in the response.
    want = row.get("expect_contains") or []
    m["answer_exact"] = float(all(_answer_has(answer, w) for w in want)) if want else None
    return m


def summarize(results: list[dict]) -> None:
    def avg(vals):
        vals = [v for v in vals if v is not None]
        return sum(vals) / len(vals) if vals else None

    def fmt(v):
        return "  —  " if v is None else f"{v:.3f}"

    keys = [k for k in ("recall", "precision", "mrr", "answer_exact", "refused",
                        "latency_s", "n_tool_calls",
                        "faithfulness", "answer_relevancy",
                        "context_precision", "context_recall")
            if any(r.get(k) is not None for r in results)]

    print(f"\n{'category':<20} {'n':>3}  " + "  ".join(f"{k[:9]:>9}" for k in keys))
    print("-" * (25 + 11 * len(keys)))
    by_cat = collections.defaultdict(list)
    for r in results:
        by_cat[r["category"]].append(r)
    for cat in sorted(by_cat):
        rs = by_cat[cat]
        print(f"{cat:<20} {len(rs):>3}  "
              + "  ".join(f"{fmt(avg([x.get(k) for x in rs])):>9}" for k in keys))
    print("-" * (25 + 11 * len(keys)))
    print(f"{'OVERALL':<20} {len(results):>3}  "
          + "  ".join(f"{fmt(avg([x.get(k) for x in results])):>9}" for k in keys))


# --------------------------------------------------------------------------
# judged metrics
# --------------------------------------------------------------------------
def judge_samples(samples: list[dict], judge_model: str):
    """RAGAS scores for `samples`, judged on LLM_BASE_URL."""
    from langchain_core.embeddings import Embeddings
    from langchain_openai import ChatOpenAI
    from ragas import EvaluationDataset, evaluate
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from ragas.llms import LangchainLLMWrapper
    from ragas.metrics import (Faithfulness, LLMContextPrecisionWithReference,
                               LLMContextRecall, ResponseRelevancy)
    from ragas.run_config import RunConfig

    import llm

    class ProjectEmbeddings(Embeddings):
        """The project's embedding model. Answer relevancy compares questions
        with questions, so both sides are embedded alike, with no query prefix."""

        def embed_documents(self, texts: list[str]) -> list[list[float]]:
            return embeddings.CURRENT.embed_documents(texts).tolist()

        def embed_query(self, text: str) -> list[float]:
            return self.embed_documents([text])[0]

    # LLM_REASONING_EFFORT is for answers; the judge keeps its model's default.
    judge = LangchainLLMWrapper(ChatOpenAI(
        model=judge_model, base_url=llm.base_url(), api_key=llm.api_key(), temperature=0.0))
    return evaluate(
        dataset=EvaluationDataset.from_list(samples),
        metrics=[Faithfulness(),
                 # strictness=1: one candidate per call, which every endpoint supports
                 ResponseRelevancy(strictness=1),
                 LLMContextPrecisionWithReference(), LLMContextRecall()],
        llm=judge, embeddings=LangchainEmbeddingsWrapper(ProjectEmbeddings()),
        run_config=RunConfig(max_workers=4, timeout=180),
    )


# --------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["rag", "full", "agent"], default="rag")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--categories", nargs="*")
    ap.add_argument("--no-ragas", action="store_true", help="skip LLM-judged metrics")
    ap.add_argument("--unscoped", action="store_true",
                    help="ignore each row's conference and search every conference "
                         "(measures cross-conference contamination)")
    ap.add_argument("--judge", default=JUDGE_MODEL, help="judge model for ragas metrics")
    a = ap.parse_args()

    load_dotenv(ROOT / ".env")
    tracing.sync_env()          # .env may set LANGSMITH_TRACING; re-assert off
    if not a.no_ragas and not os.environ.get("LLM_BASE_URL"):
        raise SystemExit("The RAGAS judge needs an OpenAI-compatible endpoint: set LLM_BASE_URL "
                         "and LLM_API_KEY in .env, or pass --no-ragas")
    import answer as A

    rows = load_rows(a.limit, a.categories)
    sessions = A.load_sessions()

    agent = None
    if a.mode == "agent":
        from agent_runner import AgentRunner
        agent = AgentRunner()

    print(f"running {len(rows)} questions in {a.mode} mode"
          f"{' (unscoped: all conferences)' if a.unscoped else ''}...")
    results, samples = [], []
    for i, row in enumerate(rows, 1):
        conf = None if a.unscoped else row.get("conference")
        if agent is not None:
            # The agent chooses its own tools, so "what was retrieved" is
            # whatever its tool calls surfaced — mapped back to session records
            # so every mode is scored against the same gold IDs.
            out = agent.ask(row["question"], conf)
            retrieved_ids = out["session_ids"]
            recs = [sessions[s] for s in retrieved_ids if s in sessions]
            text, latency = out["text"], out["latency_s"]
            prompt_tokens, n_tools = out["prompt_tokens"], out["n_tool_calls"]
            # Score the judge against what the agent actually saw.
            agent_contexts = out["contexts"]
        else:
            r = A.ask(a.mode, row["question"], sessions, conf)
            recs = r["sessions"]
            retrieved_ids = [s["id"] for s in recs]
            text = r["text"]
            latency = r["retrieval_s"] + r["generation_s"]
            prompt_tokens, n_tools = r["prompt_tokens"], 0

        contexts = (agent_contexts if agent is not None
                    else [A.render_session(s, n) for n, s in enumerate(recs, 1)])
        rec = {**{k: row[k] for k in ("id", "category", "question", "answerable")},
               "answer": text, "retrieved_ids": retrieved_ids,
               "prompt_tokens": prompt_tokens, "latency_s": round(latency, 2),
               "n_tool_calls": n_tools,
               **exact_metrics(row, retrieved_ids, text)}
        results.append(rec)
        samples.append({"user_input": row["question"], "retrieved_contexts": contexts,
                        "response": text, "reference": row["reference"]})
        print(f"  [{i}/{len(rows)}] {row['id']} {row['category']:<20} "
              f"recall={rec['recall'] if rec['recall'] is not None else '-':<5} "
              f"{latency:.1f}s {n_tools} tools")

    if not a.no_ragas:
        print(f"\nscoring with ragas (judge: {a.judge})...")
        scores = judge_samples(samples, a.judge)
        df = scores.to_pandas()
        colmap = {"faithfulness": "faithfulness", "answer_relevancy": "answer_relevancy",
                  "llm_context_precision_with_reference": "context_precision",
                  "context_recall": "context_recall"}
        for i, rec in enumerate(results):
            for src, dst in colmap.items():
                if src in df.columns:
                    v = df.iloc[i][src]
                    rec[dst] = None if v != v else float(v)   # NaN -> None

    RESULTS.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in results))
    summarize(results)
    print(f"\nper-question detail written to {RESULTS.name}")


if __name__ == "__main__":
    main()
