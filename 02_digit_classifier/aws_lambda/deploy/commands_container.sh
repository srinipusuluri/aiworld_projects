#!/usr/bin/env bash
# Plain commands: deploy the app as a container image. Run from the aws_lambda folder.
set -euo pipefail
# 0. Names
export AWS_REGION=${AWS_REGION:-us-east-2} AWS_PAGER=""
APP=${APP:-my-ai-app-box}
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
REGISTRY=$ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com
IMAGE=$REGISTRY/$APP:v1

# 1. Execution role
aws iam create-role --role-name $APP-role --assume-role-policy-document '{
  "Version":"2012-10-17","Statement":[{"Effect":"Allow",
  "Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
aws iam attach-role-policy --role-name $APP-role --policy-arn \
  arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
ROLE_ARN=$(aws iam get-role --role-name $APP-role --query Role.Arn --output text)
sleep 15

# 2. Image repository, build, push
aws ecr create-repository --repository-name $APP \
  --image-scanning-configuration scanOnPush=true >/dev/null
aws ecr get-login-password | docker login --username AWS --password-stdin $REGISTRY
docker build --platform linux/arm64 --provenance=false -t $IMAGE app
docker push -q $IMAGE

# 3. Logs
aws logs create-log-group --log-group-name /aws/lambda/$APP
aws logs put-retention-policy --log-group-name /aws/lambda/$APP --retention-in-days 7

# 4. Function
aws lambda create-function --function-name $APP --role $ROLE_ARN --package-type Image \
  --code ImageUri=$IMAGE --architectures arm64 --memory-size 2048 --timeout 120 >/dev/null
aws lambda wait function-active-v2 --function-name $APP

# 5. Public address and permissions
aws lambda create-function-url-config --function-name $APP --auth-type NONE >/dev/null
aws lambda add-permission --function-name $APP --statement-id public-url --principal '*' \
  --action lambda:InvokeFunctionUrl --function-url-auth-type NONE >/dev/null
aws lambda add-permission --function-name $APP --statement-id public-invoke --principal '*' \
  --action lambda:InvokeFunction --invoked-via-function-url >/dev/null
URL=$(aws lambda get-function-url-config --function-name $APP --query FunctionUrl --output text)
echo "URL: $URL"

# 6. Warm up, then check
sleep 10
curl -s --max-time 130 ${URL}health || true
echo
./deploy/validate.sh $URL
