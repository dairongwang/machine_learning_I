#!/bin/bash
set -eu
dest=/app/submission/pipeline
mkdir -p "$dest"
cp "$(dirname "$0")"/reference/{weights.npz,predict.py,predict.sh} "$dest/"
chmod 755 /app/submission "$dest"
chmod 644 "$dest"/{weights.npz,predict.py}
chmod 755 "$dest/predict.sh"
