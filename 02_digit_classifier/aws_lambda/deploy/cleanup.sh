#!/usr/bin/env bash
# Delete everything the scripts created. Asks first.
set -uo pipefail
source "$(dirname "$0")/config.sh"
WHO=$(aws sts get-caller-identity --query Arn --output text) || exit 1
echo "Signed in as: $WHO"
read -r -p "Delete the digit classifier resources in $AWS_REGION? (yes/no) " ok
[ "$ok" = "yes" ] || exit 0
API=$(aws apigatewayv2 get-apis --query "Items[?Name=='digit-classifier-api'].ApiId | [0]" --output text)
if [ -n "$API" ] && [ "$API" != "None" ]; then
  aws apigatewayv2 delete-api --api-id "$API"
fi
aws cloudformation delete-stack --stack-name digit-classifier-stack
aws cloudformation wait stack-delete-complete --stack-name digit-classifier-stack
for f in "$FUNCTION" "$ZIP_FUNCTION"; do
  aws lambda delete-function-url-config --function-name "$f" 2>/dev/null
  aws lambda delete-function --function-name "$f" 2>/dev/null
  aws logs delete-log-group --log-group-name "/aws/lambda/$f" 2>/dev/null
done
for g in $(aws logs describe-log-groups --log-group-name-prefix /aws/lambda/digit-classifier-stack- \
           --query 'logGroups[].logGroupName' --output text); do
  aws logs delete-log-group --log-group-name "$g"
done
aws ecr delete-repository --repository-name "$REPOSITORY" --force >/dev/null 2>&1
aws iam detach-role-policy --role-name "$ROLE" \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole 2>/dev/null
aws iam delete-role --role-name "$ROLE" 2>/dev/null
echo "Done. Local leftovers: the build/ folder and Docker images (docker images, docker rmi)."
