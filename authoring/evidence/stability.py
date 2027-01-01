"""Repeat train-only fits and predictions. No outcome data from new people are read."""

import csv, hashlib, json, random, sys
from pathlib import Path
import numpy as np
import direct

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "solution"))
import model, train


def digest(x):
    return hashlib.sha256(
        json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def get(path):
    with path.open() as f:
        return {r["case"]: (r["published"], r["direct"]) for r in csv.DictReader(f)}


if __name__ == "__main__":
    d = Path(__file__).resolve().parent
    data = root / "environment/data"
    paths = list((root / "tests/histories").glob("*.csv"))
    histories = {f.stem: np.array(model.clean(model.read(f))) for f in paths}
    expected = get(d / "forecasts.csv")
    learn = get(d / "development.csv")
    assert set(expected) == set(histories) and len(expected) == 40
    records = []
    for seed in range(1, 11):
        order = sorted(histories)
        random.Random(seed).shuffle(order)
        bank = train.train(data)
        alt = direct.fit(data)
        predictions = {}
        for k in order:
            q = histories[k]
            predictions[k] = (
                model.decide(model.forecast(q.tolist(), list(bank.values()))),
                direct.predict(q, alt),
            )
        assert predictions == expected
        records.append(
            dict(
                seed=seed,
                order=digest(order),
                predictions=digest(predictions),
                windows=digest({k: [v["span"], v["lag"]] for k, v in bank.items()}),
            )
        )
        if seed <= 2:
            for k, pair in learn.items():
                q = model.clean(model.read(data / "histories" / f"{k}.csv"))
                selected = [d for i, d in bank.items() if i != k]
                assert pair == (
                    model.decide(model.forecast(q, selected)),
                    direct.predict(np.array(q), {i: d for i, d in alt.items() if i != k}),
                )
        print("seed", seed, records[-1]["predictions"][:16], flush=True)
    assert len(set(r["order"] for r in records)) == 10
    assert len(set(r["predictions"] for r in records)) == 1
    assert len(set(r["windows"] for r in records)) == 1
    (d / "repeats.json").write_text(json.dumps(records, indent=2) + "\n")
