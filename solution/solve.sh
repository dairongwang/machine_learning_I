#!/bin/bash
set -euo pipefail
src="$(cd "$(dirname "$0")" && pwd)"
d=/app/submission/pipeline
mkdir -p "$d"
cp "$src/model.py" "$d/model.py"
python -B "$src/train.py" /app/data "$d"
chmod 644 "$d/bank.json" "$d"/*.bin
cat > "$d/predict.sh" <<'PREDICT'
#!/bin/bash
set -eu
exec python -B "$(dirname "$0")/model.py" "$1" "$2"
PREDICT
chmod 755 /app/submission "$d" "$d/predict.sh"
chmod 644 "$d/model.py"
