#!/bin/bash
set -euo pipefail
umask 077
cd /
mkdir -p /logs/verifier
chmod 700 /logs/verifier
# The image already seals /tests. A read-only mount cannot be chmod'ed again.
if [[ "$(stat -c '%u:%a' /tests)" != "0:700" ]]; then
    chmod 700 /tests
fi
for path in /tmp /var/tmp /dev/shm /dev/mqueue /run/lock /var/lock; do
    if [[ -d "$path" && -w "$path" ]]; then chmod 755 "$path"; fi
done
exec python -I -B /tests/grade.py
