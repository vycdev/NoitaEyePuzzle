"""Shared frozen settings, source pins and serialization for W421."""

import gzip
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "results/work/W421"
BULK = ROOT / "generated/work_W421"
NOTE = ROOT / "notes/work/WORK_W421.md"
SOURCE_PATHS = {
    "epic_en": "data/reference_texts/kalevala_english_pg5186.txt",
    "epic_fi": "data/reference_texts/kalevala_finnish_pg7000.txt",
    "tales_fi": "data/raw/gutenberg_45046_finnish.txt",
}
MANIFESTS = ("data/reference_texts/kalevala_manifest.json", "data/raw/manifest.json")
PRIMARY_CODE = ("protocol.py", "enroll.py", "score.py", "replay.py")
REFERENCE_CODE = (
    "scripts/work/W403/screen.py",
    "scripts/work/W372/samples.py",
    "scripts/work/W372/selector.py",
    "scripts/work/W372/model.py",
    "scripts/work/W214/source.py",
    "scripts/work/W214/core.py",
    "scripts/work/W060/solver.py",
)
PHASES = {"development": range(17, 34), "validation": range(34, 51)}
METHODS = ("word", "prefix4", "w403")
ARMS = ("natural", "word_order", "same_section")
HEAD = 12
TAIL = 20
WIDTH = HEAD + TAIL
QUOTA = 24
EPS = 1e-12
BINS = (0, 1, 2, 3, 3, 3, 3, 3, 4)


def utc():
    return subprocess.check_output(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True
    ).strip()


def stream(*parts):
    return random.Random(":".join(map(str, ("20261205", "W421", *parts))))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {"size": len(raw), "sha256": digest(raw)}


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def write(path, value):
    raw = (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False) + "\n").encode()
    with path.open("xb") as file:
        file.write(gzip.compress(raw, mtime=0) if path.suffix == ".gz" else raw)


def pins(paths):
    return {str(path.relative_to(ROOT)): pin(path) for path in paths}


def verify(records):
    for relative, expected in records.items():
        if pin(ROOT / relative) != expected:
            raise ValueError(f"Pin differs for {relative}")


def source_pins():
    epic, raw = (read(ROOT / name) for name in MANIFESTS)
    result = {}
    for source, relative in SOURCE_PATHS.items():
        if source == "tales_fi":
            item, = (row for row in raw["sources"] if row["file"] == Path(relative).name)
            size = item["bytes"]
        else:
            item, = (row for row in epic if row["path"] == relative)
            size = item["size_bytes"]
        result[relative] = {"size": size, "sha256": item["sha256"]}
    return result


def frozen_note():
    return NOTE.read_text().split("## Test as fixed before running\n", 1)[1].split(
        "\n## What was run\n", 1
    )[0].strip().encode()


def freeze():
    record = {
        "utc": utc(),
        "python": sys.version,
        "protocol_sha256": digest(frozen_note()),
        "manifests": pins(ROOT / name for name in MANIFESTS),
        "sources": source_pins(),
        "code": pins([*(HERE / name for name in PRIMARY_CODE), *(ROOT / name for name in REFERENCE_CODE)]),
    }
    write(OUT / "freeze.json", record)
    return record


def verify_freeze():
    record = read(OUT / "freeze.json")
    assert digest(frozen_note()) == record["protocol_sha256"]
    for field in ("manifests", "sources", "code"):
        verify(record[field])
    return record


def phase_path(phase, content):
    return BULK / f"{phase}_{content}.json.gz"
