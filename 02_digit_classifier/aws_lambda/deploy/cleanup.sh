#!/usr/bin/env bash
# Delete everything the scripts created. Asks first.
set -uo pipefail
source "$(dirname "$0")/config.sh"
read -r -p "Delete the digit classifier resources in $AWS_REGION? (yes/no) " ok
[ "$ok" = "yes" ] || exit 0
API=$(aws apigatewayv2 get-apis --query "Items[?Name=='digit-classifier-api'].ApiId | [0]" --output text)
[ "$API" != "None" ] && aws apigatewayv2 delete-api --api-id "$API"
aws cloudformation delete-stack --stack-name digit-classifier-stack
for f in "$FUNCTION" "$ZIP_FUNCTION"; do
  aws lambda delete-function-url-config --function-name "$f" 2>/dev/null
  aws lambda delete-function --function-name "$f" 2>/dev/null
  aws logs delete-log-group --log-group-name "/aws/lambda/$f" 2>/dev/null
done
aws ecr delete-repository --repository-name "$REPOSITORY" --force >/dev/null 2>&1
aws iam detach-role-policy --role-name "$ROLE" \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole 2>/dev/null
aws iam delete-role --role-name "$ROLE" 2>/dev/null
echo "Done."
