#!/bin/bash
set -eu
exec python "$(dirname "$0")/predict.py" "$1" "$2"
