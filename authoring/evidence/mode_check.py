"""Exercise package handling with a disposable tree. No submitted files are executed."""

import os
from pathlib import Path
import stat
import sys
import tempfile
import itertools

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
import grade


def check(tmp):
    sub = tmp / "submission"
    pipeline = sub / "pipeline"
    extra = pipeline / "features"
    extra.mkdir(parents=True)
    grade.SUB = sub
    grade.ENTRY = pipeline / "predict.sh"
    entry = grade.ENTRY
    data = extra / "coefficients.bin"
    entry.write_bytes(b"exit 0\n")
    data.write_bytes(bytes(range(256)))
    count = 0
    for outer, inner, files in itertools.product(
        (0o700, 0o750, 0o755, 0o775, 0o777),
        (0o700, 0o755, 0o770, 0o777),
        (0o600, 0o644, 0o664, 0o666, 0o755, 0o777),
    ):
        sub.chmod(outer)
        pipeline.chmod(inner)
        extra.chmod(inner)
        data.chmod(files)
        entry.chmod(files)
        with tempfile.TemporaryDirectory(dir=tmp) as stage:
            resolved = grade.deploy(Path(stage))
            assert resolved.read_bytes() == b"exit 0\n"
            assert (resolved.parent / "features" / "coefficients.bin").read_bytes() == bytes(
                range(256)
            )
            for item in [sub, pipeline, extra, data, entry]:
                mode = stat.S_IMODE(item.stat().st_mode)
                required = 5 if item.is_dir() else 4
                assert mode & required == required and not mode & 0o022
            count += 1
    print(
        f"{count} permission combinations passed with identical program and nested data bytes"
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(Path(tmp))
