"""Score all locked forecasts. This is the first analysis stage that needs answers."""

import csv
import json
from pathlib import Path
import numpy as np
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "tests"))
import metric


def rows(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def analyse(predictions, truth, dev):
    data = rows(predictions)
    labels = {r["case"]: r["label"] for r in rows(truth)}
    assert len(data) == len(labels) == (60 if dev else 40)
    assert {r["case"] for r in data} == set(labels)
    target = np.array([labels[r["case"]] for r in data])
    ref = np.array([r["published"] for r in data])
    rng = np.random.default_rng(2009)
    ids = rng.integers(0, len(data), size=(10000, len(data)))
    results = {}
    for name in list(data[0])[1:]:
        values = np.array([r[name] for r in data])
        assert set(values) <= set("HC")
        hit = values == target
        gap = 100 * (hit.astype(float) - (ref == target).astype(float))
        mean = gap[ids].mean(axis=1)
        if not dev:
            result = metric.measure(values.tolist(), target.tolist())
            assert result["valid"] and result["raw"]["correct"] == hit.sum()
        results[name] = dict(
            correct=int(hit.sum()),
            total=len(data),
            points=round(100 * float(hit.mean()), 2),
            H_correct=int(hit[target == "H"].sum()),
            C_correct=int(hit[target == "C"].sum()),
            different=int((values != ref).sum()),
            difference_points=round(float(gap.mean()), 3),
            paired_se=round(float(np.std(mean, ddof=1)), 3),
            paired_interval=np.percentile(mean, [2.5, 97.5]).round(3).tolist(),
        )
    return results


if __name__ == "__main__":
    d = Path(__file__).resolve().parent
    training = analyse(d / "development.csv", root / "environment/data/labels.csv", True)
    panel = analyse(d / "forecasts.csv", root / "tests/truth.csv", False)
    for k, row in panel.items():
        print(
            k, training[k]["correct"], row["correct"], row["different"], row["paired_interval"]
        )
    (d / "results.json").write_text(
        json.dumps(dict(development=training, event2=panel), indent=2) + "\n"
    )
