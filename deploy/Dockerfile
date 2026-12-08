# The Program Atlas web app (server.py) for Cloud Run. Build from the repo root:
#   docker build -f deploy/Dockerfile .          (or: make deploy, which uses Cloud Build)
# The root Dockerfile is a different thing: the agents-cli scaffold for the ADK agent in app/.
#
# The search index is baked in: chroma/ and chunks.jsonl are build artifacts
# (gitignored; `make index`), so build from a checkout where they're current.
FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.11.16 /uv /usr/local/bin/uv
WORKDIR /srv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never

# dependencies first, so code changes don't reinstall them
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev --extra ui

COPY *.py ./
COPY app ./app
COPY sitemaps/*.py sitemaps/*-sessions.jsonl ./sitemaps/
COPY insights/*.json ./insights/
COPY static ./static
COPY chunks.jsonl ./
COPY chroma ./chroma

# Chroma opens its sqlite file read-write, so the runtime user owns the index.
RUN useradd --create-home atlas && chown -R atlas /srv/chroma
USER atlas

# FEEDBACK_FILE is only the fallback when FEEDBACK_STORE isn't firestore (deploy.sh sets it)
ENV ATLAS_PUBLIC=1 PORT=8080 PYTHONUNBUFFERED=1 FEEDBACK_FILE=/tmp/atlas-feedback.jsonl
EXPOSE 8080
CMD exec /srv/.venv/bin/uvicorn server:app --host 0.0.0.0 --port "$PORT"
