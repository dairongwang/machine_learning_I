"""Validate format, exact pass boundary and all attainable scores."""

from pathlib import Path
import sys, tomllib

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "tests"))
import metric

m = tomllib.loads((root / "task.toml").read_text())["metadata"]
assert m["pass_rule"] == "match" and m["published_score"] == 92.5 and m["score_tolerance"] == 0
for count in range(41):
    x = metric.measure(["H"] * count + ["C"] * (40 - count), ["H"] * 40)
    assert (
        x["valid"]
        and x["score"] == count * 2.5
        and (x["score"] >= m["published_score"]) == (count >= 37)
    )
for val in ("H", "C"):
    for end in ("", "\n", "\r\n"):
        assert metric.parse((val + end).encode()) == val
for value in [
    b"",
    b"c",
    b"H ",
    b" C",
    b"H\nC",
    b"C\n\n",
    b"NaN",
    b"inf",
    b"0",
    b"\x00",
    b"H\r",
]:
    try:
        metric.parse(value)
    except ValueError:
        continue
    raise AssertionError(value)
for n in (0, 39, 41):
    try:
        metric.measure(["H"] * n, ["C"] * 40)
    except ValueError:
        continue
    raise AssertionError(n)
print("All 41 counts checked. 36 gives 90 and fails. 37 gives 92.5 and matches.")
