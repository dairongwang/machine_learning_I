"""Validate fitted models and calibration without loading an answer or a test prediction."""

import sys
from pathlib import Path
from hashlib import sha256
import numpy as np
from scipy.io import loadmat

bundle = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(bundle / "solution"))
import model, train

raw = Path(sys.argv[1])
data = bundle / "environment/data"
cases = train.train(data)
orders = loadmat(raw / "dataTrain/DATOS_B.mat")["OS"].astype(int)
series = loadmat(raw / "dataTrain/DATSET_B.mat")["DATSET"].T
fields = loadmat(raw / "dataTrain/DATHC_B.mat")["DATHC"].astype(int)
nets = {}
maximum = 0.0
for i, ((key, d), (group, batch, j)) in enumerate(zip(cases.items(), fields, strict=True)):
    assert key == f"{'HC'[group - 1]}{batch}_{j}"
    assert np.array_equal(series[i], model.read(data / "templates" / f"{key}.csv"))
    assert (d["lag"], d["span"]) == tuple(orders[i])
    for k, (locations, targets, beta) in enumerate(d["heads"], 1):
        rel = "NNmodels/NET" + key.replace("_", "") + f"_{k}.mat"
        nets[rel] = sha256((raw / rel).read_bytes()).hexdigest()
        net = loadmat(raw / rel, squeeze_me=True, struct_as_record=False)["net"]
        assert all(
            v.shape == np.shape(w) for v, w in [(net.IW[0], locations), (net.LW[1, 0], targets)]
        )
        maximum = max(
            maximum,
            np.max(abs(net.IW[0] - locations)),
            np.max(abs(net.LW[1, 0] - targets)),
            np.max(abs(net.b[0] ** 2 - beta)),
        )
assert len(nets) == 236 and maximum < 1e-9
print(
    "Reproduced 59 window pairs and 236 fitted GRNNs. Maximum absolute parameter difference",
    format(maximum, ".3e"),
)
print(
    "Source net digests (combined SHA256 over sorted name, space, lowercase hex digest and newline)",
    sha256("".join(f"{k} {nets[k]}\n" for k in sorted(nets)).encode()).hexdigest(),
)
max_error = 0.0
for i in range(1, 41):
    y = loadmat(raw / f"dataTest/BP_B1_{i}.mat")["DAT"][:, 1]
    assert np.ptp(y[599:]) == 0
    x = model.read(bundle / f"tests/histories/{200 + i}.csv")
    assert len(x) == 600
    max_error = max(max_error, np.max(abs(model.clean(x) - y[:600])))
assert max_error < 1e-8
print("40 pressure histories matched. Maximum discrepancy in mmHg", format(max_error, ".3e"))
