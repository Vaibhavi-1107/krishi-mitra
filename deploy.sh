#!/bin/bash
# deploy.sh
# Deploys Krishi Mitra to Google Cloud Run.
#
# PREREQUISITES:
#   1. Google Cloud CLI installed (https://cloud.google.com/sdk/docs/install)
#   2. Run: gcloud auth login
#   3. Run: gcloud config set project YOUR_PROJECT_ID
#   4. Your .env file filled in with real keys (NOT committed to git)
#
# This script deploys directly from source - Cloud Run's buildpack
# builds the Dockerfile automatically.
#
# SECURITY NOTE: This script sets your secrets as Cloud Run environment
# variables via --set-env-vars, reading them from your local .env file
# at deploy time. Your keys are never written into the source code or
# the container image itself.

set -e

if [ ! -f .env ]; then
  echo "ERROR: .env file not found. Copy .env.example to .env and fill in your keys first."
  exit 1
fi

# Load .env into shell variables for this script only
export $(grep -v '^#' .env | xargs)

SERVICE_NAME="krishi-mitra"
REGION="${GOOGLE_CLOUD_LOCATION:-us-central1}"

echo "Deploying $SERVICE_NAME to Cloud Run (region: $REGION)..."

gcloud run deploy "$SERVICE_NAME" \
  --source . \
  --region "$REGION" \
  --allow-unauthenticated \
  --set-env-vars "GOOGLE_API_KEY=${GOOGLE_API_KEY},OPENWEATHER_API_KEY=${OPENWEATHER_API_KEY}" \
  --memory 1Gi \
  --timeout 300

echo ""
echo "Deployment complete. Your service URL is printed above."
