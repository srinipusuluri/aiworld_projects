#!/usr/bin/env bash
# Plain commands: deploy the app as a zip. Run from the aws_lambda folder.
set -euo pipefail
# 0. Names
export AWS_REGION=${AWS_REGION:-us-east-2} AWS_PAGER=""
APP=${APP:-my-ai-app}

# 1. Execution role: what the function may do
aws iam create-role --role-name $APP-role --assume-role-policy-document '{
  "Version":"2012-10-17","Statement":[{"Effect":"Allow",
  "Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
aws iam attach-role-policy --role-name $APP-role --policy-arn \
  arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
ROLE_ARN=$(aws iam get-role --role-name $APP-role --query Role.Arn --output text)
sleep 15   # give IAM time to publish the new role

# 2. Package
./deploy/build_zip.sh

# 3. Logs, kept 7 days
aws logs create-log-group --log-group-name /aws/lambda/$APP
aws logs put-retention-policy --log-group-name /aws/lambda/$APP --retention-in-days 7

# 4. Function
aws lambda create-function --function-name $APP --role $ROLE_ARN \
  --runtime python3.13 --handler lambda_function.handler --architectures arm64 \
  --zip-file fileb://build/function.zip --memory-size 1024 --timeout 15 \
  --environment 'Variables={BACKEND=numpy}' >/dev/null
aws lambda wait function-active-v2 --function-name $APP

# 5. Public HTTPS address and its two permissions
aws lambda create-function-url-config --function-name $APP --auth-type NONE >/dev/null
aws lambda add-permission --function-name $APP --statement-id public-url --principal '*' \
  --action lambda:InvokeFunctionUrl --function-url-auth-type NONE >/dev/null
aws lambda add-permission --function-name $APP --statement-id public-invoke --principal '*' \
  --action lambda:InvokeFunction --invoked-via-function-url >/dev/null
URL=$(aws lambda get-function-url-config --function-name $APP --query FunctionUrl --output text)
echo "URL: $URL"

# 6. Check it
sleep 10
./deploy/validate.sh $URL
