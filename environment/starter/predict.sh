#!/bin/bash
set -eu
exec python -B "$(dirname "$0")/predict.py" "$1" "$2"
