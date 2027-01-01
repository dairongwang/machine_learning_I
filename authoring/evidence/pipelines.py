"""Standalone command-line reproductions, without the answer file."""

from pathlib import Path
import sys, subprocess, os, shutil, tempfile, csv, time, hashlib, random, json

root = Path(__file__).resolve().parents[2]
target = Path(sys.argv[1]).resolve()
python = sys.executable
env = dict(
    PATH="/usr/local/bin:/usr/bin:/bin",
    PYTHONDONTWRITEBYTECODE="1",
    OMP_NUM_THREADS="1",
    OPENBLAS_NUM_THREADS="1",
    MKL_NUM_THREADS="1",
    NUMEXPR_NUM_THREADS="1",
)
with tempfile.TemporaryDirectory() as d:
    base = Path(d)
    src = base / "inputs"
    src.mkdir()
    for entry in ("templates", "labels.csv"):
        p = root / "environment/data" / entry
        if p.is_dir():
            shutil.copytree(p, src / entry)
        else:
            shutil.copyfile(p, src / entry)
    progs = {}
    for method in ("published", "direct"):
        out = base / method
        out.mkdir()
        for file in ["model.py", "train.py"] if method == "published" else ["direct.py"]:
            source = (
                root / "solution" / file
                if method == "published"
                else Path(__file__).with_name(file)
            )
            shutil.copyfile(source, out / file)
        cmd = (
            ["train.py", str(src), str(out)]
            if method == "published"
            else ["direct.py", "fit", str(src)]
        )
        subprocess.run([python, "-B", *cmd], env=env, cwd=out, check=True)
        progs[method] = out / ("model.py" if method == "published" else "direct.py")
    shutil.rmtree(src)
    order = sorted((root / "tests/histories").glob("*.csv"))
    assert len(order) == 40
    random.Random(2009).shuffle(order)
    times = {k: [] for k in progs}
    rows = []
    for hist in order:
        row = {"case": hist.stem}
        for k, program in progs.items():
            with tempfile.TemporaryDirectory(dir=d) as scratch:
                x = Path(scratch) / "history.csv"
                shutil.copyfile(hist, x)
                y = Path(scratch) / "answer.txt"
                before = time.monotonic()
                subprocess.run(
                    [python, "-B", str(program), str(x), str(y)],
                    cwd=scratch,
                    env=dict(env, HOME=scratch, TMPDIR=scratch),
                    check=True,
                    timeout=90,
                )
                times[k].append(time.monotonic() - before)
                assert y.read_bytes() in (b"H\n", b"C\n")
                row[k] = y.read_text().strip()
        rows.append(row)
    with target.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["case", *progs])
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: r["case"]))
    print("Panel digest", hashlib.sha256(target.read_bytes()).hexdigest())
    for k, v in times.items():
        print(k, len(v), "calls, maximum seconds", round(max(v), 3))
