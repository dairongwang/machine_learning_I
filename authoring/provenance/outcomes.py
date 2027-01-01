"""Copy exactly the organizer-provided Event 2 classes by record ID."""

import sys
from pathlib import Path
import hashlib

source = Path(sys.argv[1])
rows = [line.split() for line in source.read_text("ascii").splitlines()]
assert len(rows) == 40 and {int(k) for k, v in rows} == set(range(201, 241))
assert all(v in ("H", "C") for k, v in rows)
print(hashlib.sha256(source.read_bytes()).hexdigest(), " event-2-answers.txt")
Path(sys.argv[2]).write_text("case,label\n" + "".join(f"{k},{v}\n" for k, v in rows))
