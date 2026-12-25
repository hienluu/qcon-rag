# Shared settings for deploy/setup.sh and deploy/deploy.sh. Override any of these
# from the environment, e.g. PROJECT=my-proj make deploy.
PROJECT=${PROJECT:-$(gcloud config get-value project 2>/dev/null)}
REGION=${REGION:-us-west1}
SERVICE=${SERVICE:-qcon-atlas}
REPO=${REPO:-qcon-atlas}                                  # Artifact Registry repository
RUN_SA=${RUN_SA:-qcon-atlas-run@${PROJECT}.iam.gserviceaccount.com}
FIRESTORE_DB=${FIRESTORE_DB:-atlas-feedback}             # a named database; leaves (default) alone

# .env key -> Secret Manager name. Values never pass through the command line.
SECRETS=("GEMINI_API_KEY:atlas-gemini-api-key" "LLM_API_KEY:atlas-llm-api-key" "EMBEDDING_API_KEY:atlas-embedding-api-key" "DECISION_MODEL_API_KEY:atlas-decision-api-key" "LANGSMITH_API_KEY:atlas-langsmith-api-key")
# .env keys copied as plain environment variables (not secret)
PLAIN_ENV=(LLM_BASE_URL LLM_MODEL LLM_PROVIDER LLM_REASONING_EFFORT LLM_JSON_MODE
           EMBEDDING_BASE_URL EMBEDDING_MODEL EMBEDDING_DIMS
           DECISION_MODEL DECISION_MODEL_BASE_URL DECISION_TIMEOUT_MS)

# Read one key from .env exactly as the app does (python-dotenv handles quoting).
envval() { .venv/bin/python -c 'import sys; from dotenv import dotenv_values; print(dotenv_values(".env").get(sys.argv[1]) or "", end="")' "$1"; }

[ -n "$PROJECT" ] || { echo "No GCP project: set PROJECT or run gcloud config set project ..." >&2; exit 1; }
