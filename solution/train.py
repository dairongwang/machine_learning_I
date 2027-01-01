# Public method by J. Henriques and T. Rocha (2009). Python implementation.
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit the study's four linked GRNNs separately for each historical admission."""

import sys
import struct
import json
import csv
from pathlib import Path
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
import model


def fit(history, order, width):
    series = history[600 - width :]
    z = 2 * (series - series[width - 1]) / np.ptp(series)
    centres = sliding_window_view(z[: width - 1], order).copy()
    blocks = []
    # Model selection uses the last fitted column, joining blocks continuously.
    endpoint = 0.0
    sse = 0.0
    for part in range(4):
        first = order + 15 * part
        outputs = sliding_window_view(z[first:], 15)[: len(centres)].copy()
        norms = np.sum(centres**2, axis=1)
        squared = np.maximum(0, norms[:, None] + norms - 2 * (centres @ centres.T))
        spread = 20.0
        while True:
            beta = np.log(2.0) / spread**2
            kernel = np.exp(-beta * squared)
            estimate = kernel @ outputs / kernel.sum(axis=1, keepdims=True)
            if np.abs(estimate[-60:] - outputs[-60:]).sum() / 60 <= 20:
                break
            spread *= 0.9
        blocks.append((centres, outputs.T, beta))
        joined = estimate[-1] - estimate[-1, 0] + endpoint
        sse += np.square(joined - outputs[-1]).sum()
        endpoint = joined[-1]
        centres = np.hstack([centres, estimate])
    return sse, blocks


def choose(y):
    best = float("inf")
    for width in range(120, 171, 10):
        for order in range(60, 81, 10):
            if width - order < 60:
                continue
            loss, heads = fit(y, order, width)
            if loss < best:
                best = loss
                result = {
                    "span": width,
                    "lag": order,
                    "heads": heads,
                    "shape": model.unit(y[600 - width : 600].tolist()),
                }
    result["heads"] = [(x.tolist(), t.tolist(), float(b)) for x, t, b in result["heads"]]
    return result


def train(root):
    with (root / "labels.csv").open() as f:
        cases = [r["case"] for r in csv.DictReader(f) if r["case"] != "C2_4"]
    return {
        key: choose(np.array(model.read(root / "templates" / f"{key}.csv"))) for key in cases
    }


if __name__ == "__main__":
    records = train(Path(sys.argv[1]))
    root = Path(sys.argv[2])
    index = []
    for i, d in enumerate(records.values()):
        name = f"donor{i}.bin"
        with (root / name).open("wb") as f:
            for centres, outputs, beta in d.pop("heads"):
                f.write(struct.pack("<d", beta))
                for arr in (centres, outputs):
                    f.write(np.asarray(arr, dtype="<f8").tobytes())
        index.append(dict(d, file=name))
    (root / "bank.json").write_text(json.dumps(index, allow_nan=False))
