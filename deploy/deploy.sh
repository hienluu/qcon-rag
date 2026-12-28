#!/usr/bin/env bash
# Build deploy/Dockerfile on Cloud Build and deploy it to Cloud Run as a public
# service with limits. Run deploy/setup.sh once first.
set -euo pipefail
cd "$(dirname "$0")/.."
source deploy/config.sh

for f in chroma chunks.jsonl insights/insights.json; do
  [ -e "$f" ] || { echo "$f is missing: run make index / make insights first" >&2; exit 1; }
done
# The index is baked into the image and the model comes from .env: they must match.
.venv/bin/python -c 'import chromadb, embeddings
embeddings.CURRENT.check_index(chromadb.PersistentClient(path="chroma").get_collection("qcon_sessions").metadata)'
TAG=$(git rev-parse --short HEAD)$([ -n "$(git status --porcelain --untracked-files=no)" ] && echo "-dirty-$(date +%H%M%S)" || true)
IMAGE="$REGION-docker.pkg.dev/$PROJECT/$REPO/atlas:$TAG"
echo "== Building $IMAGE"
gcloud builds submit --config deploy/cloudbuild.yaml --substitutions "_IMAGE=$IMAGE" --project "$PROJECT" .

# plain settings from .env, plus the public-mode knobs
envs="ATLAS_PUBLIC=1@FEEDBACK_STORE=firestore@FIRESTORE_DATABASE=$FIRESTORE_DB"
envs+="@ASK_PER_HOUR=${ASK_PER_HOUR:-20}@ASK_PER_DAY=${ASK_PER_DAY:-2000}"
envs+="@SUGGEST_PER_HOUR=${SUGGEST_PER_HOUR:-15}@SUGGEST_PER_DAY=${SUGGEST_PER_DAY:-1500}"   # "For my work"
envs+="@LANGSMITH_PROJECT=${LANGSMITH_PROJECT:-qcon-atlas-testers}"
for k in "${PLAIN_ENV[@]}"; do v=$(envval "$k"); [ -n "$v" ] && envs+="@$k=$v"; done
secrets=""
for pair in "${SECRETS[@]}"; do
  key=${pair%%:*}; name=${pair#*:}
  gcloud secrets describe "$name" --project "$PROJECT" >/dev/null 2>&1 && secrets+="${secrets:+,}$key=$name:latest"
done

echo "== Deploying $SERVICE"
gcloud run deploy "$SERVICE" --image "$IMAGE" --region "$REGION" --project "$PROJECT" \
  --service-account "$RUN_SA" --allow-unauthenticated \
  --set-env-vars "^@^$envs" --set-secrets "$secrets" \
  --cpu 1 --memory 1Gi --concurrency 20 --min-instances 1 --max-instances "${MAX_INSTANCES:-2}" \
  --timeout 300 --cpu-boost
echo "URL: $(gcloud run services describe "$SERVICE" --region "$REGION" --project "$PROJECT" --format 'value(status.url)')"
