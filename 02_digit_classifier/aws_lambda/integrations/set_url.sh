#!/usr/bin/env bash
# Copy the integration examples with your address filled in:  ./set_url.sh https://...
set -euo pipefail
cd "$(dirname "$0")"
URL=${1:?"give your function address"}
URL=${URL%/}
[[ $URL =~ ^https://[A-Za-z0-9.-]+$ ]] || { echo "Use a plain https:// host address"; exit 1; }
rm -rf ready && mkdir ready
cp -R website salesforce python ready/
grep -rl __API_URL__ ready | while read -r file; do
  sed "s|__API_URL__|$URL|g" "$file" > "$file.new" && mv "$file.new" "$file"
done
echo "Ready-to-use copies are in integrations/ready/"
