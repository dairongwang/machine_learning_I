"""Generate predictions from development data without access to the event key.
Usage: python experiments.py development|queries DEST.csv
"""

import csv
import sys
from pathlib import Path
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
import direct

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root / "solution"), str(root / "environment")]
import model, train
from starter import predict as start


def features(q):
    values = [q[-1]]
    for t in [5, 15, 30, 60, 120, 360, 600]:
        x = q[-t:]
        values.extend(
            [
                np.median(x),
                x.std(),
                x.min(),
                x.max(),
                x[-1] - x[0],
                (x <= 60).mean(),
                (x <= 65).mean(),
                np.polyfit(np.arange(t), x, 1)[0],
            ]
        )
    return values


def learn(keys, q, labels, levels):
    inputs = [features(q[k]) for k in keys]
    y = [labels[k] for k in keys]
    methods = {
        "logistic": make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=1000)),
        "rbf": make_pipeline(StandardScaler(), SVC(C=3)),
        "trees": ExtraTreesClassifier(n_estimators=256, random_state=42, n_jobs=1),
    }
    for clf in methods.values():
        clf.fit(inputs, y)
    limit = start.fit((levels[i], labels[i]) for i in keys)
    return methods, limit


def predictions(history, bank, alternative, raw, trained):
    methods, limit = trained
    result = {name: est.predict([features(history)])[0] for name, est in methods.items()}
    result.update(
        constant="C",
        starter=start.classify(start.level(raw), limit),
        persistence=start.classify(history[-1], 60),
        recent65=start.classify(np.median(history[-10:]), 65),
        recent_mean=start.classify(np.mean(history[-30:]), 60),
    )
    # A decreasing pressure can turn around. A linear forecast ignores that.
    estimate = np.polyval(np.polyfit(np.arange(-29, 1), history[-30:], 1), np.arange(1, 61))
    result["trend"] = model.decide(estimate)
    # Transfer a single historical pressure change curve without a regression.
    best = max(
        alternative.values(), key=lambda x: np.corrcoef(history[-120:], x[0][480:600])[0, 1]
    )[0]
    result["nearest"] = model.decide(best[600:] - best[599] + history[-1])
    result["direct"] = direct.predict(history, alternative)
    path = np.array(model.forecast(history.tolist(), list(bank.values())))
    result["strict_window"] = (
        "H"
        if np.convolve(
            ((path >= 10) & (path <= 60)).astype(int), np.ones(30), mode="valid"
        ).max()
        >= 27
        else "C"
    )
    result["published"] = model.decide(path)
    return result


def run(dev, output):
    data = root / "environment/data"
    with (data / "labels.csv").open() as f:
        y = {r["case"]: r["label"] for r in csv.DictReader(f)}
    original = {k: model.read(data / "histories" / (k + ".csv")) for k in y}
    q = {k: np.array(model.clean(x)) for k, x in original.items()}
    levels = {k: start.level(x) for k, x in original.items()}
    ref = train.train(data)
    alt = direct.fit(data)
    assert len(ref) == len(alt) == 59
    if not dev:
        trained = learn(list(y), q, y, levels)
    rows = []
    directory = data if dev else root / "tests"
    for file in sorted((directory / "histories").glob("*.csv")):
        k = file.stem
        if dev:
            trained = learn([i for i in y if i != k], q, y, levels)
        else:
            assert k not in y
        raw = model.read(file)
        current = np.array(model.clean(raw))
        assert np.allclose(direct.prepare(np.asarray(raw)), current, atol=1e-8, rtol=0)
        pred = predictions(
            current,
            {i: r for i, r in ref.items() if i != k},
            {i: r for i, r in alt.items() if i != k},
            raw,
            trained,
        )
        rows.append({"case": k, **pred})
    assert len(rows) == (60 if dev else 40)
    with output.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    if dev:
        for name in list(rows[0])[1:]:
            print(name, sum(r[name] == y[r["case"]] for r in rows), "of 60")
        print("Full fit starter threshold", start.fit((levels[i], y[i]) for i in y))
        print(
            "Direct and published use the same window pair for",
            sum((ref[i]["span"], ref[i]["lag"]) == alt[i][1:] for i in ref),
            "of 59 donors",
        )


if __name__ == "__main__":
    assert sys.argv[1] in ("development", "queries")
    run(sys.argv[1] == "development", Path(sys.argv[2]))
