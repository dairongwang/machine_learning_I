"""Confirm raw training pressure channel, cutoff and processed template against each other."""

import sys
import re
import numpy as np
from pathlib import Path
from unittest.mock import patch

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "solution"))
import model

src = Path(sys.argv[1])
code = (src / "codeMatlab/mainPreProcessingABPSignal.m").read_text(encoding="latin1")
data = root / "environment/data"
errors = []
original_filter = model.smooth
for group in ("C1", "C2", "H1", "H2"):
    names = re.findall("'(" + group.lower() + "_a[0-9]+)'", code)
    folder = src / "MIMIC_TRAIN_TXT"
    cuts = np.loadtxt(folder / f"{group.lower()}_Indice.txt")[:, 0].astype(int)
    for j, (name, cut) in enumerate(zip(names, cuts, strict=True), 1):
        k = f"{group}_{j}"
        col = 7 if k in {"H1_2", "H1_8", "H2_9", "H2_13", "C2_4"} else 5
        arr = [
            (-99.99 if line.split()[col].startswith(b"-99.99") else float(line.split()[col]))
            for line in (folder / f"{name}.txt").read_bytes().rstrip().splitlines()
        ]
        assert arr[cut - 601 : cut - 1] == model.read(data / "histories" / f"{k}.csv")
        # Original longer-record filtering uses 0.8, unlike new-patient inference.
        with patch.object(model, "smooth", lambda seq, pole: original_filter(seq, 0.8)):
            expected = np.array(model.clean(arr)[cut - 600 : cut + 60])
        got = np.array(model.read(data / "templates" / f"{k}.csv"))
        error = np.max(abs(expected - got))
        if error > 1e-8:
            print(k, "discrepancy", error)
        errors.append(error)
print(
    len(errors), "training histories. Maximum template difference", format(max(errors), ".3e")
)
assert len(errors) == 60 and max(errors) < 1e-8
