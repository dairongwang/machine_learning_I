"""Recreate MAP inputs from a local copy of the public Henriques directory.
Run with the directory as argv[1] and a writable destination root as argv[2].
No answers or challenge results are read here.
"""

from pathlib import Path
import re, sys
import numpy as np
from scipy.io import loadmat
from hashlib import sha256

src, dst = map(Path, sys.argv[1:])
seen = {}


def source(name):
    file = src / name
    seen[name] = sha256(file.read_bytes()).hexdigest()
    return file


def write(path, v, size):
    assert len(v) == size and np.isfinite(v).all()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("map_mmHg\n" + "".join(f"{float(x)!r}\n" for x in v))


dev = dst / "environment/data"
lab = "case,label\n"
script = source("codeMatlab/mainPreProcessingABPSignal.m").read_text(encoding="latin1")
for group in ["H1", "H2", "C1", "C2"]:
    names = re.findall("'(" + group.lower() + "_a[0-9]+)'", script)
    assert len(names) == 15
    offsets = np.loadtxt(source(f"MIMIC_TRAIN_TXT/{group.lower()}_Indice.txt"))[:, 0].astype(
        int
    )
    for j, (name, cut) in enumerate(zip(names, offsets, strict=True), 1):
        key = f"{group}_{j}"
        # Training text lines contain time and date before the physiological fields.
        col = 7 if key in {"H1_2", "H1_8", "H2_9", "H2_13", "C2_4"} else 5
        lines = source(f"MIMIC_TRAIN_TXT/{name}.txt").read_bytes().splitlines()
        history = [float(row.split()[col]) for row in lines[cut - 601 : cut - 1]]
        write(dev / "histories" / f"{key}.csv", history, 600)
        # Only for fitting historical donors. Full-record filtering can see the future.
        trace = loadmat(source(f"dataTrain/BP_{key}.mat"))["DAT"][:, 1]
        write(dev / "templates" / f"{key}.csv", trace, 660)
        lab += f"{key},{group[0]}\n"
(dev / "labels.csv").write_text(lab)

cal = (
    source("codeMatlab/mmBaseGain.m")
    .read_text(encoding="latin1")
    .split("if dataSet=='B' & sinal=='BP'")[1]
    .split("[")[1]
    .split("]")[0]
)
for i, (gain, baseline) in enumerate(np.fromstring(cal, sep=" ").reshape(40, 2), 1):
    # The b segment is the ten hours preceding T0. No c segment is used.
    x = (
        loadmat(source(f"MIMIC_TEST_MAT/{200 + i}bnm.mat"))["val"]
        .astype(float)
        .reshape((600, 60))
    )
    write(dst / "tests/histories" / f"{200 + i}.csv", ((x - baseline) / gain).mean(axis=1), 600)
    file = source(f"dataTest/BP_B1_{i}.mat")
    assert np.ptp(loadmat(file)["DAT"][599:, 1]) == 0
for s in ["DATSET", "DATHC", "DATOS"]:
    source("dataTrain/" + s + "_B.mat")
for m in [
    "mainForecastABPSignal",
    "mainMergeHC",
    "mainTrainABPSignal",
    "mmAHEepisode",
    "mmCorrelation",
    "mmFilter",
    "mmGRNNTrain",
    "mmInputXX",
    "mmMissingValues",
    "mmModelSet",
    "mmNormalize",
    "mmOutputPrediction",
    "mmPredictionModel",
    "mmResampling",
    "mmWindowDat",
]:
    source("codeMatlab/" + m + ".m")
out = dst / "authoring/provenance"
out.mkdir(exist_ok=True, parents=True)
(out / "sources.sha256").write_text("".join(f"{seen[n]}  {n}\n" for n in sorted(seen)))
