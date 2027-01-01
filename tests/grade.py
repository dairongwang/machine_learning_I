"""Read trusted data here. Run the participant and output reader under a separate uid."""

import csv
import ctypes
import secrets
import shutil
import json
import os
from pathlib import Path
import signal
import stat
import subprocess as sp
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from metric import measure, parse

SUB = Path("/app/submission")
ENTRY = SUB / "pipeline/predict.sh"

LOGS = Path("/logs/verifier")
IDS = range(40000, 60000)
DEADLINE = 90


class Invalid(Exception):
    pass


READ = """
import os, sys, stat
fd = os.open(sys.argv[1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_NOCTTY)
s = os.fstat(fd)
if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1 or not 0 < s.st_size <= int(sys.argv[2]):
    sys.exit(1)
with os.fdopen(fd, 'rb') as src:
    blob = src.read(s.st_size + 1)
if len(blob) != s.st_size:
    sys.exit(1)
sys.stdout.buffer.write(blob)
"""


def inventory():
    """Check structure before changing any permission or running any participant."""
    for folder in (SUB, ENTRY.parent):
        if not stat.S_ISDIR(folder.lstat().st_mode):
            raise Invalid("Submission directories must be real")
    if list(SUB.iterdir()) != [ENTRY.parent]:
        raise Invalid("Unexpected submission contents")
    todo = [SUB]
    nodes = []
    while todo:
        path = todo.pop()
        meta = path.lstat()
        if stat.S_ISDIR(meta.st_mode):
            todo.extend(path.iterdir())
        elif not stat.S_ISREG(meta.st_mode) or meta.st_nlink != 1:
            raise Invalid("Expected regular package files without links")
        nodes.append((path, meta))
    entry = ENTRY.lstat()
    if not stat.S_ISREG(entry.st_mode) or entry.st_size == 0:
        raise Invalid("Missing or empty entry point")
    return nodes


def checked_open(path, original):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_NOCTTY
    if stat.S_ISDIR(original.st_mode):
        flags |= os.O_DIRECTORY
    fd = os.open(path, flags)
    current = os.fstat(fd)
    if not os.path.samestat(current, original) or (
        not stat.S_ISDIR(current.st_mode) and current.st_nlink != 1
    ):
        os.close(fd)
        raise Invalid("Submission changed during validation")
    return fd


def deploy(staging):
    """Transport can reset owner and mode bits. Enforce access on the received tree."""
    try:
        nodes = inventory()
    except OSError as exc:
        raise Invalid("Missing or inaccessible package") from exc

    copy_needed = False
    for path, meta in nodes:
        directory = stat.S_ISDIR(meta.st_mode)
        mode = 0o755 if directory else (0o555 if meta.st_mode & 0o111 else 0o444)
        fd = checked_open(path, meta)
        try:
            # The verifier is the sole process with write access during setup.
            # On a read-only mount even 0777 cannot be written. Do not chmod it.
            readonly = bool(os.fstatvfs(fd).f_flag & os.ST_RDONLY)
            if not readonly:
                if meta.st_uid in IDS:
                    os.fchown(fd, 0, 0)
                if stat.S_IMODE(meta.st_mode) != mode:
                    os.fchmod(fd, mode)
            current = os.fstat(fd)
            if not readonly and (current.st_uid in IDS or current.st_mode & 0o022):
                raise Invalid("Cannot protect submission from worker writes")
            required = 0o005 if directory else 0o004
            if (
                current.st_mode & required != required
                or current.st_uid in IDS
                or current.st_gid in IDS
            ):
                copy_needed = True
        finally:
            os.close(fd)
    if not copy_needed:
        return ENTRY

    # Some read-only transports keep owner-only files. Relocate the verified tree
    # once, preserving relative paths. The original was secured above as well.
    dirs = []
    for path, meta in nodes:
        if path == SUB:
            continue
        dest = staging / path.relative_to(SUB)
        if stat.S_ISDIR(meta.st_mode):
            dest.mkdir(mode=0o700)
            dirs.append(dest)
        else:
            with os.fdopen(checked_open(path, meta), "rb") as src, dest.open("xb") as dst:
                shutil.copyfileobj(src, dst)
                os.fchmod(dst.fileno(), 0o555 if meta.st_mode & 0o111 else 0o444)
    for directory in reversed(dirs):
        directory.chmod(0o555)
    staging.chmod(0o711)
    return staging / "pipeline" / "predict.sh"


def cleanup():
    # PR_SET_CHILD_SUBREAPER adopts orphans, even across a double fork and setsid.
    end = time.monotonic() + 20
    while True:
        try:
            if os.waitpid(-1, os.WNOHANG)[0]:
                continue
        except ChildProcessError:
            return
        if time.monotonic() > end:
            raise RuntimeError("Worker cleanup did not finish")
        for p in Path("/proc").glob("[0-9]*/stat"):
            try:
                rest = p.read_bytes().rsplit(b")", 1)[1].split()
                if int(rest[1]) == os.getpid():
                    os.kill(int(p.parent.name), signal.SIGKILL)
            except (FileNotFoundError, ProcessLookupError, PermissionError):
                pass
        time.sleep(0.01)


def run(args, cwd, seconds, uid, read=False):
    command = [
        "/usr/bin/setpriv",
        f"--reuid={uid}",
        f"--regid={uid}",
        "--clear-groups",
        "--no-new-privs",
        "--bounding-set=-all",
        *args,
    ]
    env = dict(
        PATH="/usr/local/bin:/usr/bin:/bin",
        HOME=str(cwd),
        TMPDIR=str(cwd),
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        NUMEXPR_NUM_THREADS="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    try:
        with sp.Popen(
            command,
            cwd=cwd,
            env=env,
            start_new_session=True,
            close_fds=True,
            stdin=sp.DEVNULL,
            stdout=sp.PIPE if read else sp.DEVNULL,
            stderr=sp.DEVNULL,
        ) as p:
            try:
                blob, _ = p.communicate(timeout=seconds)
            except sp.TimeoutExpired as exc:
                p.kill()
                raise Invalid("Command timed out") from exc
            if p.returncode:
                raise Invalid(
                    "Invalid output file"
                    if read
                    else f"Prediction exited with status {p.returncode}"
                )
            return blob
    finally:
        cleanup()


def predict(src, uid, entry):
    # Only the working directory is writable. The query has no source identifier.
    with tempfile.TemporaryDirectory(dir="/tmp", prefix="record-") as folder:
        base = Path(folder)
        base.chmod(0o711)
        work = base / "work"
        work.mkdir(mode=0o700)
        os.chown(work, uid, uid)
        current = base / "history.csv"
        current.write_bytes(src.read_bytes())
        current.chmod(0o444)
        dest = work / "answer.txt"
        run(["/bin/bash", str(entry), str(current), str(dest)], work, DEADLINE, uid)
        blob = run(
            [sys.executable, "-I", "-B", "-S", "-c", READ, str(dest), "3"],
            base,
            15,
            uid,
            True,
        )
        try:
            return parse(blob)
        except ValueError as exc:
            raise Invalid("Expected exactly H or C") from exc


def evaluate():
    with (ROOT / "truth.csv").open(newline="") as f:
        panel = list(csv.DictReader(f))
    if len(panel) != 40 or len(set(r["case"] for r in panel)) != 40:
        raise RuntimeError("Invalid panel")
    if ctypes.CDLL(None).prctl(36, 1, 0, 0, 0):
        raise RuntimeError("Cannot supervise worker")
    rng = secrets.SystemRandom()
    rng.shuffle(panel)
    # Keep the old results in trusted memory and a private transcript.
    fixed = []
    with (
        tempfile.TemporaryDirectory(dir=LOGS, prefix="sealed-") as seal,
        tempfile.TemporaryDirectory(dir="/tmp", prefix="submitted-") as staging,
    ):
        entry = deploy(Path(staging))
        for row, uid in zip(panel, rng.sample(IDS, len(panel))):
            res = predict(ROOT / "histories" / (row["case"] + ".csv"), uid, entry)
            (Path(seal) / row["case"]).write_text(res)
            fixed.append(res)
        return measure(fixed, [r["label"] for r in panel])


def report(name, data):
    path = LOGS / name
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, allow_nan=False) + "\n")
    temp.replace(path)


if __name__ == "__main__":
    start = int(time.time() * 1000)
    try:
        result = evaluate()
    except Invalid as exc:
        result = dict(score=0, valid=False, raw=dict(error=str(exc)))
    except Exception as exc:
        # Record setup errors separately from invalid predictions. Never invent a score.
        print(f"Verifier error: {type(exc).__name__}: {exc}", file=sys.stderr)
        result = dict(
            score=0,
            valid=False,
            raw=dict(
                error="Verifier setup or execution failed",
                kind=type(exc).__name__,
                errno=getattr(exc, "errno", None),
            ),
        )
    report("reward-details.json", result)
    # Validity only. The platform owns the scientific pass decision and reward.
    stop = int(time.time() * 1000)
    ok = result["valid"]
    summary = dict(
        tests=1,
        passed=int(ok),
        failed=int(not ok),
        skipped=0,
        pending=0,
        other=0,
        start=start,
        stop=stop,
    )
    item = dict(
        name="Prediction file validity",
        status="passed" if ok else "failed",
        duration=stop - start,
    )
    report(
        "ctrf.json",
        dict(results=dict(tool=dict(name="pressure-forecast"), summary=summary, tests=[item])),
    )
    print(json.dumps(result, allow_nan=False))
