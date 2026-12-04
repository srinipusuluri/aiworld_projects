# Helper functions used by the deploy scripts.
ensure_role() {
  if ! aws iam get-role --role-name "$ROLE" >/dev/null 2>&1; then
    aws iam create-role --role-name "$ROLE" --assume-role-policy-document '{
      "Version": "2012-10-17",
      "Statement": [{"Effect": "Allow", "Action": "sts:AssumeRole",
                     "Principal": {"Service": "lambda.amazonaws.com"}}]
    }' >/dev/null
    # The only permission the app needs: writing its own logs.
    aws iam attach-role-policy --role-name "$ROLE" --policy-arn \
      arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
    echo "Created role $ROLE; waiting for IAM to spread the news..."
    sleep 12
  fi
  ROLE_ARN=$(aws iam get-role --role-name "$ROLE" --query Role.Arn --output text)
}

exists() { aws lambda get-function --function-name "$1" >/dev/null 2>&1; }

wait_ready() {   # a new function must become Active; an update must finish
  aws lambda wait function-active-v2 --function-name "$1"
  aws lambda wait function-updated-v2 --function-name "$1"
}

protect() {   # limit cost: log retention and a cap on parallel copies
  aws logs create-log-group --log-group-name "/aws/lambda/$1" 2>/dev/null || true
  aws logs put-retention-policy --log-group-name "/aws/lambda/$1" --retention-in-days 7
  local out
  if ! out=$(aws lambda put-function-concurrency --function-name "$1" \
             --reserved-concurrent-executions 5 2>&1); then
    if grep -q UnreservedConcurrentExecution <<<"$out"; then
      echo "Note: could not reserve concurrency (small account quota)."
    else
      echo "$out" >&2; return 1
    fi
  fi
}

public_url() {   # give the function a public HTTPS address
  if ! aws lambda get-function-url-config --function-name "$1" >/dev/null 2>&1; then
    aws lambda create-function-url-config --function-name "$1" --auth-type NONE >/dev/null
  fi
  # A public URL needs BOTH permissions below (AWS rule since October 2025).
  allow "$1" public-url --action lambda:InvokeFunctionUrl --function-url-auth-type NONE
  allow "$1" public-invoke --action lambda:InvokeFunction --invoked-via-function-url
  URL=$(aws lambda get-function-url-config --function-name "$1" \
        --query FunctionUrl --output text)
  echo "$1 is live at: $URL"
}

allow() {   # add a permission, ignoring "already exists"
  local name=$1 sid=$2 out; shift 2
  if ! out=$(aws lambda add-permission --function-name "$name" --statement-id "$sid" \
             --principal '*' "$@" 2>&1); then
    grep -q ResourceConflictException <<<"$out" || { echo "$out" >&2; return 1; }
  fi
}
