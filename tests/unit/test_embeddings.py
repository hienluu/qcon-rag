"""embeddings.py without network or keys: what is sent for queries vs documents,
which key goes where, cache names, and the index/model mismatch check."""
from __future__ import annotations

import pathlib
import sys
from types import SimpleNamespace as NS

import numpy as np
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import embeddings as E  # noqa: E402

URL = "https://embed.example/v1"
QWEN = "momento/Qwen/Qwen3-Embedding-8B"
VARS = ("EMBEDDING_BASE_URL", "EMBEDDING_MODEL", "EMBEDDING_DIMS", "EMBEDDING_API_KEY",
        "LLM_BASE_URL", "LLM_API_KEY", "GEMINI_API_KEY")


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for v in VARS:
        monkeypatch.delenv(v, raising=False)


def fake_openai(embedder, sent, width=None):
    """Answers out of order and un-normalized, as an endpoint may."""
    def create(model, input, dimensions):
        sent.append(NS(model=model, input=input, dims=dimensions))
        rows = [NS(index=i, embedding=[float(i + 1)] + [2.0] * ((width or dimensions) - 1))
                for i in range(len(input))]
        return NS(data=rows[::-1])
    client = NS(embeddings=NS(create=create))
    client.with_options = lambda **kw: client
    embedder.__dict__["client"] = client
    return embedder


def test_instruction_goes_on_queries_only():
    sent = []
    e = fake_openai(E.Embedder(QWEN, 4, URL), sent)
    e.embed_query("agent memory")
    e.embed_documents(["a talk"])
    e.embed_for_clustering(["a talk"])
    assert [s.input for s in sent] == [[E.QWEN_QUERY + "agent memory"], ["a talk"], ["a talk"]]
    assert E.QWEN_QUERY.endswith("\nQuery:")


def test_no_qwen_instruction_for_other_models():
    sent = []
    fake_openai(E.Embedder("text-embedding-3-small", 4, URL), sent).embed_query("q")
    assert sent[0].input == ["q"]


def test_gemini_task_types():
    sent = []

    def embed_content(model, contents, config):
        sent.append((contents, config.task_type, config.output_dimensionality))
        return NS(embeddings=[NS(values=[1.0, 2.0, 2.0]) for _ in contents])
    e = E.Embedder(dims=3)
    e.__dict__["client"] = NS(models=NS(embed_content=embed_content))
    v, norm = e.query_with_norm("q")
    e.embed_documents(["d"])
    assert sent == [(["q"], "RETRIEVAL_QUERY", 3), (["d"], "RETRIEVAL_DOCUMENT", 3)]
    assert norm == pytest.approx(3.0) and np.linalg.norm(v) == pytest.approx(1.0)


def test_batches_keep_order_and_are_normalized():
    sent = []
    n = E.BATCH + 3
    v = fake_openai(E.Embedder(QWEN, 4, URL), sent).embed_documents([str(i) for i in range(n)])
    assert [len(s.input) for s in sent] == [E.BATCH, 3]
    assert np.allclose(np.linalg.norm(v, axis=1), 1.0)
    first = v[:E.BATCH, 0]
    assert (np.diff(first) > 0).all()           # response order was reversed


def test_wrong_vector_size_raises():
    e = fake_openai(E.Embedder(QWEN, 4, URL), [], width=8)
    with pytest.raises(RuntimeError, match="expected"):
        e.embed_query("q")


def test_slug_is_a_filename_and_unique():
    slugs = {E.Embedder().slug, E.Embedder(QWEN, 1536, URL).slug, E.Embedder(QWEN, 1024, URL).slug}
    assert len(slugs) == 3 and not any("/" in s for s in slugs)
    assert E.Embedder().slug == "gemini-embedding-001-1536"      # existing cache files


def test_index_mismatch_is_refused():
    gemini, qwen = E.Embedder(), E.Embedder(QWEN, 1536, URL)
    qwen.check_index({"hnsw:space": "cosine", **qwen.index_metadata()})
    gemini.check_index({"hnsw:space": "cosine"})                 # unstamped = old Gemini index
    for e, meta in ((qwen, None), (gemini, qwen.index_metadata()),
                    (E.Embedder(QWEN, 1024, URL), qwen.index_metadata())):
        with pytest.raises(RuntimeError, match="make index"):
            e.check_index(meta)


def test_from_env(monkeypatch):
    assert E.from_env() == E.Embedder()
    monkeypatch.setenv("EMBEDDING_MODEL", QWEN)
    with pytest.raises(ValueError, match="together"):
        E.from_env()
    monkeypatch.setenv("EMBEDDING_BASE_URL", URL)
    monkeypatch.setenv("EMBEDDING_DIMS", "1024")
    assert E.from_env() == E.Embedder(QWEN, 1024, URL)


def test_llm_key_only_reused_on_the_same_host(monkeypatch):
    e = E.Embedder(QWEN, 1536, URL)
    monkeypatch.setenv("LLM_API_KEY", "llm")
    monkeypatch.setenv("LLM_BASE_URL", "https://other.example/v1")
    with pytest.raises(RuntimeError, match="EMBEDDING_API_KEY"):
        e.api_key()
    monkeypatch.setenv("LLM_BASE_URL", "https://embed.example/v1/")
    assert e.api_key() == "llm"
    monkeypatch.setenv("EMBEDDING_API_KEY", "own")
    assert e.api_key() == "own"
