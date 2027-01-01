from pathlib import Path
import csv
import shutil
from starter.predict import level, load, fit, classify

root = Path(__file__).resolve().parent
data = root / "data"
with (data / "labels.csv").open() as f:
    levels = {
        r["case"]: (level(load(data / "histories" / (r["case"] + ".csv"))), r["label"])
        for r in csv.DictReader(f)
    }
with (root / "development.csv").open("w") as f:
    print("case,prediction", file=f)
    for key, (x, y) in levels.items():
        threshold = fit(v for k, v in levels.items() if k != key)
        print(key, classify(x, threshold), sep=",", file=f)
out = root / "starter_fit"
out.mkdir(exist_ok=True)
for name in ["predict.py", "predict.sh"]:
    shutil.copyfile(root / "starter" / name, out / name)
(out / "limit.txt").write_text(str(fit(levels.values())) + "\n")
