#!/usr/bin/env bash
# Deploy template.yaml with the newest image in ECR. Run deploy_container.sh once first.
set -euo pipefail
source "$(dirname "$0")/config.sh"
TAG=$(aws ecr describe-images --repository-name "$REPOSITORY" \
      --query 'sort_by(imageDetails,&imagePushedAt)[-1].imageTags[0]' --output text)
URI=$(aws ecr describe-repositories --repository-names "$REPOSITORY" \
      --query 'repositories[0].repositoryUri' --output text)
aws cloudformation deploy --stack-name digit-classifier-stack \
  --template-file "$ROOT/deploy/template.yaml" \
  --parameter-overrides ImageUri="$URI:$TAG" \
  --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND
aws cloudformation describe-stacks --stack-name digit-classifier-stack \
  --query 'Stacks[0].Outputs' --output table
