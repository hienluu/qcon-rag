#!/usr/bin/env bash
# One-time GCP setup for the Atlas on Cloud Run. Safe to re-run: each step
# skips what already exists, except secrets, which get a new version from .env.
set -euo pipefail
cd "$(dirname "$0")/.."
source deploy/config.sh
echo "Project $PROJECT · region $REGION · service $SERVICE"

echo "== APIs"
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com \
  secretmanager.googleapis.com firestore.googleapis.com --project "$PROJECT"

echo "== Artifact Registry repository $REPO"
gcloud artifacts repositories describe "$REPO" --location "$REGION" --project "$PROJECT" >/dev/null 2>&1 ||
  gcloud artifacts repositories create "$REPO" --repository-format docker --location "$REGION" \
    --description "Program Atlas images" --project "$PROJECT"

echo "== Firestore database $FIRESTORE_DB (feedback)"
gcloud firestore databases describe --database "$FIRESTORE_DB" --project "$PROJECT" >/dev/null 2>&1 ||
  gcloud firestore databases create --database "$FIRESTORE_DB" --location "$REGION" \
    --type firestore-native --project "$PROJECT"

echo "== Runtime service account $RUN_SA"
gcloud iam service-accounts describe "$RUN_SA" --project "$PROJECT" >/dev/null 2>&1 ||
  gcloud iam service-accounts create "${RUN_SA%%@*}" --display-name "Program Atlas (Cloud Run)" --project "$PROJECT"
echo "== Delete question records after 90 days (public.QUESTION_DAYS)"
gcloud firestore fields ttls update expire_at --collection-group=atlas_questions \
  --database="$FIRESTORE_DB" --enable-ttl --async --project "$PROJECT" >/dev/null
# Firestore read/write only; nothing else in the project.
gcloud projects add-iam-policy-binding "$PROJECT" --member "serviceAccount:$RUN_SA" \
  --role roles/datastore.user --condition None --quiet >/dev/null

echo "== Secrets from .env"
for pair in "${SECRETS[@]}"; do
  key=${pair%%:*}; name=${pair#*:}
  val=$(envval "$key")
  if [ -z "$val" ]; then echo "   $key not in .env: skipped"; continue; fi
  gcloud secrets describe "$name" --project "$PROJECT" >/dev/null 2>&1 ||
    gcloud secrets create "$name" --replication-policy automatic --project "$PROJECT" >/dev/null
  printf '%s' "$val" | gcloud secrets versions add "$name" --data-file - --project "$PROJECT" >/dev/null
  gcloud secrets add-iam-policy-binding "$name" --member "serviceAccount:$RUN_SA" \
    --role roles/secretmanager.secretAccessor --project "$PROJECT" >/dev/null
  echo "   $key -> $name (new version)"
done
echo "Done. Next: make deploy"
