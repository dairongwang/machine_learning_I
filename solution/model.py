# Public method by J. Henriques and T. Rocha (2009). Python implementation.
# SPDX-License-Identifier: GPL-3.0-or-later
"""A one-patient forecast using a bank of nonlinear historical trajectories."""

import csv
import struct
import json
import math
from pathlib import Path
import sys


def smooth(v, pole):
    # Forward/backward low-pass filter, odd reflection with three padded points.
    a = [2 * v[0] - v[j] for j in (3, 2, 1)] + v + [2 * v[-1] - v[j] for j in (-2, -3, -4)]
    for _ in range(2):
        last = a[0]
        for j, val in enumerate(a):
            last = pole * last + (1 - pole) * val
            a[j] = last
        a.reverse()
    return a[3:-3]


def clean(signal):
    """Apply the study's gap, jump and edge handling to the history only."""
    marked = [i for i, y in enumerate(signal) if y <= -49.99]
    v = list(signal)
    for i in marked:
        v[i] = 0.0
    if marked and 590 < marked[-1] + 1 < 595:
        v[marked[-1] :] = smooth(v[marked[-1] :], 0.8)
    v = [x if x < 199 else 0.0 for x in v]
    jumps = [i for i in range(1, len(v) - 1) if abs(v[i + 1] - v[i]) > 5]
    for i in jumps:
        v[i] = v[i - 1]
    filled = v.copy()
    i = 0
    while i < len(v) - 1:
        if v[i] == 0:
            left = i
            while i < len(v) - 1 and v[i] == 0:
                i += 1
            a = v[max(0, left - 5) : left + 1]
            b = v[i : i + 6]
            low = sum(a) / len(a)
            high = sum(b) / len(b)
            for j in range(left, i + 1):
                filled[j] = low + (high - low) * (j - left) / (i - left)
        i += 1
    return smooth(filled, 0.75)


def unit(v):
    mu = sum(v) / len(v)
    x = [t - mu for t in v]
    d = math.hypot(*x) or 1
    return [t / d for t in x]


def models(donor):
    if "heads" in donor:
        yield from donor["heads"]
        return
    with Path(__file__).with_name(donor["file"]).open("rb") as f:
        n = donor["span"] - donor["lag"]
        for i in range(4):
            (beta,) = struct.unpack("<d", f.read(8))
            width = donor["lag"] + 15 * i
            centres = struct.iter_unpack(f"<{width}d", f.read(n * width * 8))
            outputs = struct.iter_unpack(f"<{n}d", f.read(n * 15 * 8))
            yield centres, outputs, beta


def transfer(q, donor):
    n = donor["lag"]
    y = q[-donor["span"] :]
    scale = max(y) - min(y)
    x = [2 * (a - y[-1]) / (scale or 1.0) for a in y[-n - 1 : -1]]
    path = []
    for centres, outputs, beta in models(donor):
        weights = [math.exp(-beta * math.dist(x, c) ** 2) for c in centres]
        z = sum(weights)
        block = [math.sumprod(row, weights) / z for row in outputs]
        path.extend(block)
        x.extend(block)
    extent = max(path) - min(path)
    if extent == 0:
        return [y[-1]] * len(path)
    return [y[-1] + scale * (a - path[0]) / extent for a in path]


def forecast(q, bank):
    by_width = {w: unit(q[-w:]) for w in set(d["span"] for d in bank)}
    similarity = [math.sumprod(by_width[d["span"]], d["shape"]) for d in bank]
    need = 0.20 * sum(s for s in similarity if s > 0)
    path = [0.0] * 60
    mass = 0.0
    for j in sorted(range(len(bank)), key=lambda i: (similarity[i], i), reverse=True)[:-2]:
        if mass >= need:
            break
        w = similarity[j]
        mass += w
        path = [a + w * b for a, b in zip(path, transfer(q, bank[j]))]
    return [x / mass for x in path] if mass else [q[-1]] * 60


def decide(path):
    # The published software's alarm on an estimated trajectory is a proxy
    # for onset. The actual outcomes come from the event organizers.
    return "H" if any(sum(v < 60 for v in path[j : j + 19]) >= 17 for j in range(42)) else "C"


def read(path):
    with open(path, newline="") as f:
        return [float(r["map_mmHg"]) for r in csv.DictReader(f)]


if __name__ == "__main__":
    bank = json.loads(Path(__file__).with_name("bank.json").read_text())
    Path(sys.argv[2]).write_text(decide(forecast(clean(read(sys.argv[1])), bank)) + "\n")
