#!/usr/bin/env bash
# Option C: put an API Gateway HTTP API, with rate limits, in front of a function.
set -euo pipefail
source "$(dirname "$0")/config.sh"
NAME=digit-classifier-api
TARGET=${1:-$ZIP_FUNCTION}

ARN=$(aws lambda get-function --function-name "$TARGET" \
      --query Configuration.FunctionArn --output text)
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
ID=$(aws apigatewayv2 get-apis --query "Items[?Name=='$NAME'].ApiId | [0]" --output text)
if [ "$ID" = "None" ]; then
  ID=$(aws apigatewayv2 create-api --name "$NAME" --protocol-type HTTP \
       --target "$ARN" --query ApiId --output text)
fi
# At most 5 requests a second, with short bursts of 10.
aws apigatewayv2 update-stage --api-id "$ID" --stage-name '$default' \
  --default-route-settings ThrottlingBurstLimit=10,ThrottlingRateLimit=5 >/dev/null
if ! out=$(aws lambda add-permission --function-name "$TARGET" \
     --statement-id "api-gateway-$ID" --action lambda:InvokeFunction \
     --principal apigateway.amazonaws.com \
     --source-arn "arn:aws:execute-api:$AWS_REGION:$ACCOUNT:$ID/*" 2>&1); then
  grep -q ResourceConflictException <<<"$out" || { echo "$out" >&2; exit 1; }
fi
echo "API Gateway address: $(aws apigatewayv2 get-api --api-id "$ID" \
     --query ApiEndpoint --output text)/"
