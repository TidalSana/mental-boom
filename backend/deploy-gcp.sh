#!/bin/bash

# GCP Cloud Run deployment script for mental-boom backend

set -e

# Configuration
PROJECT_ID="mental-boom"
SERVICE_NAME="mental-boom-backend"
REGION="us-central1"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

echo "🚀 Deploying mental-boom backend to GCP Cloud Run..."

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ gcloud CLI not found. Install it first: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Build and deploy
echo "📦 Building Docker image..."
gcloud builds submit --tag ${IMAGE_NAME} --project ${PROJECT_ID}

echo "🚀 Deploying to Cloud Run..."
gcloud run deploy ${SERVICE_NAME} \
  --image ${IMAGE_NAME} \
  --platform managed \
  --region ${REGION} \
  --allow-unauthenticated \
  --set-env-vars RIOT_API_KEY=${RIOT_API_KEY},ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY},REDIS_URL=${REDIS_URL} \
  --memory 512Mi \
  --cpu 1 \
  --max-instances 10 \
  --project ${PROJECT_ID}

echo "✅ Deployment complete!"
echo "🌐 Your API is live at: $(gcloud run services describe ${SERVICE_NAME} --region ${REGION} --format 'value(status.url)')"
