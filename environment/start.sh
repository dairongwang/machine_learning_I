#!/bin/bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
python -B "$here/start.py"
python -B "$here/score.py" "$here/development.csv"
