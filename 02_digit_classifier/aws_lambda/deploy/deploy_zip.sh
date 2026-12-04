#!/usr/bin/env bash
# Option B: small zip package -> Lambda -> public URL. No Docker.
set -euo pipefail
source "$(dirname "$0")/config.sh"
source "$(dirname "$0")/lib.sh"

"$ROOT/deploy/build_zip.sh"
ensure_role
if exists "$ZIP_FUNCTION"; then
  aws lambda update-function-code --function-name "$ZIP_FUNCTION" \
    --zip-file "fileb://$ROOT/build/function.zip" >/dev/null
else
  aws lambda create-function --function-name "$ZIP_FUNCTION" \
    --runtime python3.13 --handler lambda_function.handler \
    --zip-file "fileb://$ROOT/build/function.zip" --role "$ROLE_ARN" \
    --architectures arm64 --memory-size 1024 --timeout 15 \
    --environment 'Variables={BACKEND=numpy}' >/dev/null
fi
wait_ready "$ZIP_FUNCTION"
protect "$ZIP_FUNCTION"
public_url "$ZIP_FUNCTION"
