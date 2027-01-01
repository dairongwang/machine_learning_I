"""Event 2. One correct classification is one point before scaling."""


def parse(blob):
    if blob not in {letter + end for letter in (b"H", b"C") for end in (b"", b"\n", b"\r\n")}:
        raise ValueError("Expected one H or C")
    return chr(blob[0])


def measure(pred, truth):
    if len(pred) != 40 or len(truth) != 40 or any(c not in ("H", "C") for c in [*pred, *truth]):
        raise ValueError("Expected 40 complete classifications")
    n = sum(x == y for x, y in zip(pred, truth))
    return dict(score=round(100 * n / 40, 2), valid=True, raw=dict(correct=n, total=40))
