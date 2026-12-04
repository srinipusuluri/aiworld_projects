#!/usr/bin/env bash
# Delete what commands_zip.sh or commands_container.sh created for one APP name.
set -uo pipefail
export AWS_REGION=${AWS_REGION:-us-east-2} AWS_PAGER=""
APP=${APP:?"set APP to the name you used"}
aws lambda delete-function-url-config --function-name $APP
aws lambda delete-function --function-name $APP
aws logs delete-log-group --log-group-name /aws/lambda/$APP
aws ecr delete-repository --repository-name $APP --force >/dev/null 2>&1   # image path only
aws iam detach-role-policy --role-name $APP-role --policy-arn \
  arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name $APP-role
echo "Deleted $APP"
