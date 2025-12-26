#!/usr/bin/env bash
set -euo pipefail
# Deploy the backend suite to Cloud Run directly from local (requires gcloud auth)
SERVICE=${SERVICE:-marketing-backend}
REGION=${REGION:-us-central1}
PROJECT=${PROJECT:-}
if [ -z "$PROJECT" ]; then echo "Set PROJECT=<gcp-project-id>"; exit 1; fi
IMG=gcr.io/$PROJECT/$SERVICE:$(date +%Y%m%d-%H%M%S)

# Build container
gcloud builds submit genai-for-marketing-main/backend_apis --tag "$IMG" --project "$PROJECT"

# Deploy container
gcloud run deploy "$SERVICE" \
  --image "$IMG" \
  --region "$REGION" \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=${GEMINI_API_KEY:-},DB_URL=${DB_URL:-},CSE_API_KEY=${CSE_API_KEY:-},CSE_CX=${CSE_CX:-} \
  --project "$PROJECT"

echo "Deployed service: $SERVICE in $REGION (project $PROJECT)"
