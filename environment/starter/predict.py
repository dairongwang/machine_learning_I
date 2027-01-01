"""Forecast from the median pressure during the most recent 15 minutes."""

from pathlib import Path
import csv
from statistics import median
import sys


def load(path):
    with open(path, newline="") as f:
        return [float(row["map_mmHg"]) for row in csv.DictReader(f)]


def level(history):
    usable = [v for v in history[-15:] if 10 <= v < 199]
    if not usable:
        usable = [v for v in history if 10 <= v < 199][-15:]
    return median(usable) if usable else 80.0


def classify(value, limit):
    return "H" if value <= limit else "C"


def fit(pairs):
    # Count patients once. Prefer a threshold closer to the event boundary on ties.
    pairs = list(pairs)
    return max(
        range(50, 91), key=lambda t: (sum(classify(x, t) == y for x, y in pairs), -abs(t - 60))
    )


if __name__ == "__main__":
    limit = float(Path(__file__).with_name("limit.txt").read_text())
    Path(sys.argv[2]).write_text(classify(level(load(sys.argv[1])), limit) + "\n")
