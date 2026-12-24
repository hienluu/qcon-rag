import os
import pathlib
import sys

from dotenv import load_dotenv
from openai import OpenAI

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import tracing  # noqa: E402

load_dotenv(ROOT / ".env")
tracing.sync_env()          # every load_dotenv() must be followed by this; see CLAUDE.md

api_key = os.environ.get("LLM_API_KEY")
if not api_key:
    raise SystemExit("LLM_API_KEY is not set; add it to .env")

client = OpenAI(base_url=os.environ.get("LLM_BASE_URL", "https://api.gomomento.ai/v1"),
                api_key=api_key)
MODEL = "momento/Qwen/Qwen3-Embedding-8B"
# Documents: send the plain text, up to 64 per call
docs = client.embeddings.create(model=MODEL, input=["first doc", "second doc"], dimensions=1024)
# Search queries: add an instruction, with no space after "Query:"
query = client.embeddings.create(
    model=MODEL,
    input="Instruct: Given a web search query, retrieve relevant passages that answer the query\nQuery:your question",
    dimensions=1024,
)
vector = query.data[0].embedding

print("Document embeddings:", [doc.embedding for doc in docs.data])
print("Query embedding:", vector)
print("Embedding size:", len(vector))
