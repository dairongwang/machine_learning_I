"""Score a complete list of Event 2 development predictions."""

from pathlib import Path
import csv, sys

here = Path(__file__).resolve().parent
truth = {r["case"]: r["label"] for r in csv.DictReader((here / "data/labels.csv").open())}
with open(sys.argv[1], newline="") as f:
    reader = csv.DictReader(f)
    predictions = list(reader)
if (
    reader.fieldnames != ["case", "prediction"]
    or len(predictions) != len(truth)
    or {r["case"] for r in predictions} != set(truth)
    or any(r["prediction"] not in ("H", "C") or None in r for r in predictions)
):
    raise SystemExit("Expected one case,prediction row for each H and C example")
n = sum(r["prediction"] == truth[r["case"]] for r in predictions)
print(f"{n}/{len(truth)} correct, {100 * n / len(truth):.2f} points")
