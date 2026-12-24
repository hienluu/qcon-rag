"""The one embedding model for the whole project.

Indexing, both query paths (search.py, engine.py) and theme clustering
(build_insights.py) all embed through here, so the model and dimensions can't
drift apart. Changing either invalidates the index: re-run `make index` (and
`make insights`), or query vectors will silently mis-rank against old ones.

Unlike generation (llm.py), embeddings always stay on Gemini.

Things that are easy to get wrong, handled here:
- Asymmetric task types: documents use RETRIEVAL_DOCUMENT, queries use
  RETRIEVAL_QUERY. Mixing them degrades retrieval with no error.
- Truncated MRL dims (1536 of 3072) are not unit-norm (~0.69), and Chroma's
  cosine space expects unit vectors: always pass results through normalize().
"""
from __future__ import annotations

import numpy as np

MODEL = "gemini-embedding-001"
DIMS = 1536


def embed_raw(client, texts: list[str], task: str) -> np.ndarray:
    """One embed_content call; rows are NOT normalized. Callers batch and
    handle rate limits (see index_sessions.with_rate_limit)."""
    from google.genai import types
    r = client.models.embed_content(
        model=MODEL, contents=texts,
        config=types.EmbedContentConfig(task_type=task, output_dimensionality=DIMS))
    return np.asarray([e.values for e in r.embeddings], dtype=np.float32)


def normalize(v: np.ndarray) -> np.ndarray:
    """L2-normalize a vector or each row of a matrix."""
    return v / np.linalg.norm(v, axis=-1, keepdims=True)
