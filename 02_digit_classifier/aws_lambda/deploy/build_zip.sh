#!/usr/bin/env bash
# Build the small zip package (NumPy only). No Docker needed.
set -euo pipefail
source "$(dirname "$0")/config.sh"
cd "$ROOT"
rm -rf build && mkdir -p build/package

# Fetch Linux ARM builds of the libraries, even from a Mac or Windows PC.
python3 -m pip install -q --target build/package \
  --platform manylinux_2_28_aarch64 --platform manylinux2014_aarch64 \
  --implementation cp --python-version 3.13 --only-binary=:all: \
  -r app/requirements-zip.txt

cp app/backend.py app/lambda_function.py build/package/
cp -R app/digits app/web build/package/
mkdir -p build/package/models
cp app/models/cnn_weights.npz build/package/models/
find build/package -name __pycache__ -type d -prune -exec rm -rf {} +

(cd build/package && zip -qr9 ../function.zip .)
echo "Unzipped: $(du -sm build/package | cut -f1) MB  (Lambda limit 250 MB)"
echo "Zipped:   $(du -sm build/function.zip | cut -f1) MB  (direct upload limit 50 MB)"
