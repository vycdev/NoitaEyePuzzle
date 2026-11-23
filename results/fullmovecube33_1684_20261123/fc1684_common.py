"""Shared paths, awake clock and compact receipts for step 1684."""
from hashlib import file_digest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
WORK = ROOT / "generated/fullmovecube33_1684"
LANE3 = ROOT.parent / "NoitaEyePuzzle-lane3"
sys.path.insert(0, str(ROOT / "scripts"))

from fm1577_common import GIB, PYTHON, awake, read, utc, write


def pin(path):
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                sha256=digest, bytes=path.stat().st_size)


def checked(record):
    path = ROOT / record["path"]
    assert pin(path) == record, path
    return path


def checkpoint(name, **record):
    row = dict(utc=utc(), awake=awake(), **record)
    write(OUT / (name + ".json"), row)
    return row
