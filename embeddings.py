"""The one embedding model for the whole project.

Indexing, both query paths (search.py, engine.py) and theme clustering
(build_insights.py) all embed through here, so they can't drift apart.

Configuration (.env):

  EMBEDDING_BASE_URL=...   any OpenAI-compatible endpoint (…/v1). Set it together
  EMBEDDING_MODEL=...      with the model; with neither, Gemini is used
  EMBEDDING_DIMS=1536      vector size
  EMBEDDING_API_KEY=...    optional; LLM_API_KEY is used when both endpoints are
                           on the same host (it is never sent to another one)

Changing the model or size means `make index` and `make insights`. The index is
stamped with the model that built it and check_index() refuses a mismatch:
two models at the same size would otherwise mis-rank with no error.

Things that are easy to get wrong, handled here:
- Queries and documents are embedded differently. Gemini takes a task type;
  Qwen3 wants an instruction in front of the query and nothing on documents.
  Mixing them up degrades retrieval with no error.
- Shortened vectors may not be unit-norm (Gemini's come back at ~0.69) and
  Chroma's cosine space expects unit vectors, so every result is normalized.
"""
from __future__ import annotations

import os
import pathlib
import re
import time
from dataclasses import dataclass
from functools import cached_property
from urllib.parse import urlsplit

import numpy as np
from dotenv import load_dotenv

import tracing

load_dotenv(pathlib.Path(__file__).parent / ".env")
tracing.sync_env()          # .env must not switch tracing on; see tracing.py

GEMINI_MODEL = "gemini-embedding-001"
DEFAULT_DIMS = 1536
BATCH = 32
# Qwen3-Embedding's documented query format: no space after "Query:".
QWEN_QUERY = ("Instruct: Given a question about conference talks, retrieve talk "
              "descriptions that answer it\nQuery:")
QUERY_TIMEOUT_S = 5.0       # someone is waiting: retry a stalled call quickly
BATCH_TIMEOUT_S = 60.0


def normalize(v: np.ndarray) -> np.ndarray:
    """L2-normalize a vector or each row of a matrix."""
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def with_rate_limit(call, attempts: int = 8):
    """Retry a Gemini 429 after the delay the API asks for. The free tier allows
    100 embed requests a minute (each text counts), which a full index exceeds."""
    from google.genai import errors
    for attempt in range(attempts):
        try:
            return call()
        except errors.ClientError as e:
            if e.code != 429 or attempt == attempts - 1:
                raise
            m = re.search(r"retry in ([\d.]+)s", str(e))
            wait = float(m.group(1)) + 1 if m else 30.0
            print(f"  rate limited; waiting {wait:.0f}s")
            time.sleep(wait)


@dataclass(frozen=True)
class Embedder:
    model: str = GEMINI_MODEL
    dims: int = DEFAULT_DIMS
    base_url: str | None = None         # None: Gemini

    @property
    def slug(self) -> str:
        """Names this model's cache files, so models never share vectors."""
        return f"{re.sub(r'[^A-Za-z0-9._-]+', '-', self.model)}-{self.dims}"

    @property
    def query_prefix(self) -> str:
        return QWEN_QUERY if self.base_url and "qwen" in self.model.lower() else ""

    @property
    def query_mode(self) -> str:
        """How a query is told apart from a document, for the explorer and traces."""
        if not self.base_url:
            return "RETRIEVAL_QUERY"
        return "instruction prefix" if self.query_prefix else "plain text"

    # ------------------------------------------------------------- clients
    def api_key(self) -> str:
        if not self.base_url:
            key = os.environ.get("GEMINI_API_KEY")
            if not key:
                raise RuntimeError("GEMINI_API_KEY is not set: copy .env.example to .env and add it.")
            return key
        key = os.environ.get("EMBEDDING_API_KEY")
        if not key and urlsplit(self.base_url).netloc == urlsplit(
                os.environ.get("LLM_BASE_URL") or "").netloc:
            key = os.environ.get("LLM_API_KEY")
        if not key:
            raise RuntimeError("No key for EMBEDDING_BASE_URL: set EMBEDDING_API_KEY in .env "
                               "(LLM_API_KEY is only used when both endpoints share a host).")
        return key

    @cached_property
    def client(self):
        if not self.base_url:
            from google import genai
            return genai.Client(api_key=self.api_key())
        from openai import OpenAI
        return OpenAI(base_url=self.base_url, api_key=self.api_key())

    # ------------------------------------------------------------- embedding
    def _call(self, texts: list[str], task: str) -> np.ndarray:
        """One API call; rows are NOT normalized. `task` is Gemini's task type."""
        if not self.base_url:
            from google.genai import types
            r = self.client.models.embed_content(
                model=self.model, contents=texts,
                config=types.EmbedContentConfig(task_type=task, output_dimensionality=self.dims))
            rows = [e.values for e in r.embeddings]
        else:
            query = task == "RETRIEVAL_QUERY"
            if query:
                texts = [self.query_prefix + t for t in texts]
            r = self.client.with_options(
                timeout=QUERY_TIMEOUT_S if query else BATCH_TIMEOUT_S,
                max_retries=2 if query else 5,
            ).embeddings.create(model=self.model, input=texts, dimensions=self.dims)
            rows = [e.embedding for e in sorted(r.data, key=lambda e: e.index)]
        v = np.asarray(rows, dtype=np.float32)
        if v.shape != (len(texts), self.dims):
            raise RuntimeError(f"{self.model} returned {v.shape}, expected {(len(texts), self.dims)}")
        return v

    def query_with_norm(self, query: str) -> tuple[np.ndarray, float]:
        """Unit query vector, plus the length it had before (the explorer shows it)."""
        v = self._call([query], "RETRIEVAL_QUERY")[0]
        return normalize(v), float(np.linalg.norm(v))

    def embed_query(self, query: str) -> np.ndarray:
        return self.query_with_norm(query)[0]

    def _batch(self, texts: list[str], task: str) -> np.ndarray:
        out = [with_rate_limit(lambda b=texts[i:i + BATCH]: self._call(b, task))
               for i in range(0, len(texts), BATCH)]
        return normalize(np.vstack(out))

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        return self._batch(texts, "RETRIEVAL_DOCUMENT")

    def embed_for_clustering(self, texts: list[str]) -> np.ndarray:
        return self._batch(texts, "CLUSTERING")

    # ------------------------------------------------------------- index stamp
    def index_metadata(self) -> dict:
        return {"embed_model": self.model, "embed_dims": self.dims}

    def check_index(self, metadata: dict | None) -> None:
        """Refuse an index built with another model. An index with no stamp
        predates it, and those were all built with Gemini at 1536."""
        m = metadata or {}
        built = (m.get("embed_model", GEMINI_MODEL), m.get("embed_dims", DEFAULT_DIMS))
        if built != (self.model, self.dims):
            raise RuntimeError(
                f"The search index was built with {built[0]} at {built[1]} dimensions, but .env "
                f"selects {self.model} at {self.dims}. Run `make index`, or change EMBEDDING_*.")


def from_env() -> Embedder:
    url, model = os.environ.get("EMBEDDING_BASE_URL"), os.environ.get("EMBEDDING_MODEL")
    if bool(url) != bool(model):
        raise ValueError("set EMBEDDING_BASE_URL and EMBEDDING_MODEL together in .env, or neither")
    return Embedder(model=model or GEMINI_MODEL, base_url=url or None,
                    dims=int(os.environ.get("EMBEDDING_DIMS") or DEFAULT_DIMS))


CURRENT = from_env()
MODEL, DIMS = CURRENT.model, CURRENT.dims
