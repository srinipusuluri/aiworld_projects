#!/usr/bin/env bash
# Build the image and call it on this computer, exactly as Lambda would.
set -euo pipefail
source "$(dirname "$0")/config.sh"

docker build --platform linux/arm64 --provenance=false \
  -t "$REPOSITORY:latest" "$ROOT/app"
docker rm -f digit-local >/dev/null 2>&1 || true
docker run -d --rm --platform linux/arm64 --name digit-local \
  -p 9000:8080 "$REPOSITORY:latest" >/dev/null
trap 'docker rm -f digit-local >/dev/null' EXIT
sleep 3

URL=http://localhost:9000/2015-03-31/functions/function/invocations
echo "Health check:"
curl -s -X POST "$URL" \
  -d '{"requestContext":{"http":{"method":"GET"}},"rawPath":"/health"}'
echo
echo "Reading samples/digit_7.png:"
python3 "$ROOT/deploy/make_event.py" "$ROOT/samples/digit_7.png" |
  curl -s -X POST "$URL" -d @-
echo
