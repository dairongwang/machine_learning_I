#!/bin/bash
set -euo pipefail
umask 077
chmod 700 /tests
mkdir -p /logs/verifier
chmod 700 /logs/verifier
exec python -I -B /tests/grade.py
