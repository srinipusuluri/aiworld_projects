#!/usr/bin/env bash
# Check a deployed address from the outside:  ./deploy/validate.sh https://...
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BASE=${1:?"give the address, for example https://abc.lambda-url.us-east-2.on.aws"}
python3 "$ROOT/deploy/validate.py" "${BASE%/}" "$ROOT/samples"
