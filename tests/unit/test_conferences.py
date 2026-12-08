"""Several conferences share one index; these pin down that they stay apart.

No API calls: the dense check reuses a stored embedding from another event as the query vector,
which is the strongest possible pull toward a leak under a Boston filter.
Requires a built index (`make index`); skipped otherwise.
"""
from __future__ import annotations

import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import sessions as S  # noqa: E402
from sitemaps import conferences  # noqa: E402

HAS_INDEX = (ROOT / "chunks.jsonl").exists() and (ROOT / "chroma").exists()


# ------------------------------------------------------------- registry/data
def test_ids_unique_and_prefixed():
    recs = conferences.load_all()
    assert len({r["id"] for r in recs}) == len(recs)
    for r in recs:
        prefix = conferences.CONFERENCES[r["conference_id"]]["id_prefix"]
        assert r["id"].startswith(prefix + "/")


@pytest.mark.parametrize("raw,want", [
    ("SF", "sf-2026"), ("QCon San Francisco", "sf-2026"), ("sf-2026", "sf-2026"),
    ("Boston", "boston-2026"), ("boston2026", "boston-2026"), ("", None),
    ("NYC", "nyc-2026"), ("QCon AI New York", "nyc-2026"), ("QCon AI New York 2026", "nyc-2026"),
    ("London", "london-2026"), ("QCon London", "london-2026"), ("QCon London 2026", "london-2026"),
    ("london2026", "london-2026"),
])
def test_resolve(raw, want):
    assert conferences.resolve(raw) == want


@pytest.mark.parametrize("raw", ["QCon Tokyo", "QCon AI", "any", "Boston and NYC"])
def test_resolve_unknown_or_ambiguous_raises(raw):
    # Silently dropping the filter would answer about the wrong event.
    with pytest.raises(ValueError):
        conferences.resolve(raw)


# --------------------------------------------------------- structured queries
def test_counts_scoped_per_conference():
    assert S.aggregate_sessions(conference="boston-2026")["total"] == 52
    assert S.aggregate_sessions(conference="sf-2026")["total"] == 100
    assert S.aggregate_sessions()["total"] == 291
    assert S.aggregate_sessions(conference="nyc-2026")["total"] == 37
    assert S.aggregate_sessions(conference="london-2026")["total"] == 102


def test_weekday_ambiguous_without_conference():
    with pytest.raises(ValueError, match="ambiguous"):
        S.filter_sessions(date="monday")
    assert S.filter_sessions(date="monday", conference="sf-2026")["total"] == 37


def test_filter_never_crosses_conference():
    for conf in conferences.CONFERENCES:
        rows = S.filter_sessions(conference=conf)["sessions"]
        assert rows and {r["conference_id"] for r in rows} == {conf}


# -------------------------------------------------------------- retrievers
@pytest.fixture(scope="module")
def engine():
    if not HAS_INDEX:
        pytest.skip("no index; run `make index`")
    pytest.importorskip("chromadb")
    import os
    os.environ.setdefault("GEMINI_API_KEY", "unused-by-these-tests")
    from engine import RagEngine
    return RagEngine()


def test_bm25_prefilter_scoped(engine):
    keep = engine._keep({"conference_id": "boston-2026"})
    assert keep
    assert {engine.chunks[i]["metadata"]["conference_id"] for i in keep} == {"boston-2026"}


@pytest.mark.parametrize("other", ["sf-2026", "nyc-2026", "london-2026"])
def test_dense_filter_scoped(engine, other):
    sf = engine.col.get(where={"conference_id": other}, limit=1, include=["embeddings"])
    vec = list(sf["embeddings"][0])
    res = engine.col.query(query_embeddings=[vec], n_results=30,
                           where=engine._where({"conference_id": "boston-2026", "kind": None}),
                           include=["metadatas"])
    confs = {m["conference_id"] for m in res["metadatas"][0]}
    assert confs == {"boston-2026"}, confs
