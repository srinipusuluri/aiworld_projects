#!/usr/bin/env bash
# Option A: container image -> Amazon ECR -> Lambda -> public URL.
# Safe to run again: it updates what already exists.
set -euo pipefail
source "$(dirname "$0")/config.sh"
source "$(dirname "$0")/lib.sh"

ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
REGISTRY=$ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com
TAG=$(date +%Y%m%d-%H%M%S)
IMAGE=$REGISTRY/$REPOSITORY:$TAG

echo "1. Private image repository"
aws ecr describe-repositories --repository-names "$REPOSITORY" >/dev/null 2>&1 ||
  aws ecr create-repository --repository-name "$REPOSITORY" \
    --image-scanning-configuration scanOnPush=true >/dev/null
aws ecr put-lifecycle-policy --repository-name "$REPOSITORY" \
  --lifecycle-policy-text "file://$ROOT/deploy/lifecycle.json" >/dev/null

echo "2. Build the image"
docker build -q --platform linux/arm64 --provenance=false -t "$IMAGE" "$ROOT/app"

echo "3. Log in and push"
aws ecr get-login-password | docker login --username AWS --password-stdin "$REGISTRY"
docker push -q "$IMAGE"

echo "4. Create or update the function"
ensure_role
if exists "$FUNCTION"; then
  aws lambda update-function-code --function-name "$FUNCTION" --image-uri "$IMAGE" >/dev/null
else
  aws lambda create-function --function-name "$FUNCTION" --package-type Image \
    --code ImageUri="$IMAGE" --role "$ROLE_ARN" --architectures arm64 \
    --memory-size 2048 --timeout 120 >/dev/null
fi
wait_ready "$FUNCTION"
aws lambda update-function-configuration --function-name "$FUNCTION" --timeout 120 >/dev/null
wait_ready "$FUNCTION"
protect "$FUNCTION"

echo "5. Public address"
public_url "$FUNCTION"

echo "6. Warm up (the first start of a new image can take over a minute)"
for try in 1 2 3; do
  curl -fsS --max-time 130 "${URL}health" && echo && break
  echo "not ready yet (try $try)"; sleep 5
done
