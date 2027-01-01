#!/bin/bash
# Build the separate comparison pipeline in a fresh writable directory.
# Arguments are the solver data folder and an absent output folder.
set -euo pipefail
src="$(cd "$(dirname "$0")" && pwd)"
root="$1"
dest="$2"
mkdir "$dest"
cp "$src/direct.py" "$dest/"
python -B "$dest/direct.py" fit "$root"
cat > "$dest/predict.sh" <<'PREDICT'
#!/bin/bash
set -eu
exec python -B "$(dirname "$0")/direct.py" "$1" "$2"
PREDICT
chmod 755 "$dest" "$dest/predict.sh"
chmod 644 "$dest/direct.py" "$dest/curves.npz"
