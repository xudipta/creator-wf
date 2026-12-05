#!/usr/bin/env bash
# Download Kokoro model files (about 350 MB) into models/kokoro/ (gitignored).
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p models/kokoro
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "models/kokoro/$f" ] || curl -fL -o "models/kokoro/$f" "$base/$f"
done
pip install kokoro-onnx soundfile
echo "Kokoro ready in models/kokoro/"
