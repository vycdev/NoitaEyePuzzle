"""Stage timing and exact synthetic archive intake for EPFIN30."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

OUT = Path("results/epfin30_1495_20261120")
WORK = OUT / "generated"
OLD = Path("results/eagersuffix30_1487_20261120")
REV = "b06879a83b24d2484e07ba5718fd71852a42fd75"
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
GIB = 1 << 30
RESERVE = 150
CASES = {
    "pilot_fi0": ("PINS", "fi0"),
    "dev_fi0": ("PINS", "fi0"),
    "pilot_en1": ("PINS", "en1"),
    "sealed_fi1": ("GATE_INPUTS", "fi1"),
    "sealed_en0": ("GATE_INPUTS", "en0"),
    "deck31_fi0": ("DECK31_INPUTS", "fi0"),
    "shuffle": ("GATE_INPUTS", "null"),
}
DIAG = ("pilot_fi0", "pilot_en1", "sealed_fi1")
GRID = ("E", "E+P", "P1-4", "P5-9", "deck", "hidden10")
ARCHIVE = {
    "pilot_fi0": {"E": ("STAGE1", "fi0"), "E+P": ("STAGE2", "fi0")},
    "pilot_en1": {"E": ("STAGE1", "en1"), "E+P": ("OPTIONAL", "en1")},
    "sealed_fi1": {"E+P": ("STAGE3", "fi1")},
    "sealed_en0": {"E+P": ("STAGE3", "en0")},
    "deck31_fi0": {"E+P": ("DECK31", "fi0")},
    "shuffle": {"E+P": ("STAGE3", "null")},
}
PORT = {
    "es1487_engine.py": "epf1495_engine_frozen.py",
    "w4r1482_paths.py": "epf1495_paths_frozen.py",
    "es1487_checks.py": "epf1495_checks.py",
}


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, payload):
    data = json.dumps(payload, indent=2) + "\n"
    tmp = WORK / "tmp" / (Path(path).name + ".writing")
    tmp.write_text(data)
    tmp.replace(path)
    return payload


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def elapsed():
    return awake() - read(OUT / "START.json")["awake_ns"] / 1e9


def remaining():
    return read(OUT / "START.json")["awake_cap_seconds"] - elapsed()


def clock():
    return dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(elapsed(), 3),
                remaining_seconds=round(remaining(), 3), free_bytes=shutil.disk_usage(WORK).free)


def checkpoint(name, **fields):
    row = write(OUT / f"{name}.json", clock() | fields)
    print(f'{name}: {row["awake_seconds"]:.1f}s', flush=True)
    return row


def check_headroom(seconds=0):
    if shutil.disk_usage(WORK).free < 6 * GIB:
        raise RuntimeError("Disk floor: under 6 GiB free")
    if remaining() < seconds + RESERVE:
        raise RuntimeError(f"Awake time remaining cannot fit {seconds}s plus closeout")


def pin(path):
    p = Path(path)
    with p.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return dict(path=str(p), bytes=p.stat().st_size, sha256=digest)


def verify(spec):
    assert pin(spec["path"]) == spec, spec["path"]
    return spec["path"]


def entries():
    return {label: {key: row[key] for key in ("clause", "root", "answer")}
            for label, (receipt, case) in CASES.items()
            for row in [read(OLD / f"{receipt}.json")["cases"][case]]}


def historical(label, arm):
    receipt, case = ARCHIVE[label][arm]
    return read(OLD / f"{receipt}.json")["cases"][case]


def setup():
    for directory in ("tmp", "cache", "outputs"):
        (WORK / directory).mkdir(parents=True, exist_ok=True)
    for variable in ("TMPDIR", "TEMP", "TMP"):
        os.environ[variable] = str((WORK / "tmp").resolve())
    for variable in ("PYTHONPYCACHEPREFIX", "XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH"):
        os.environ[variable] = str((WORK / "cache").resolve())
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                     "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[variable] = "1"
    os.environ["PYTHONHASHSEED"] = "0"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"


def port():
    rows = []
    for source, local in PORT.items():
        spec = f"{REV}:scripts/{source}"
        data = subprocess.check_output(["git", "show", spec])
        blob = subprocess.check_output(["git", "rev-parse", spec], text=True).strip()
        rows.append(dict(source=spec, blob=blob, sha256=hashlib.sha256(data).hexdigest(),
                         local=pin(Path("scripts") / local)))
    dependencies = {}
    for name in ("cl1466_engine", "dc1483_lean", "cs1464_engine", "cg1426_pool", "ds1484_packets",
                 "ds1484_checks", "cl1466_checks", "sc1409_sat", "sc1409_replay_io",
                 "sc1409_replay_sat", "lr1434_score"):
        path = Path("scripts") / f"{name}.py"
        spec = f"{REV}:{path}"
        assert subprocess.check_output(["git", "show", spec]) == path.read_bytes(), path
        dependencies[str(path)] = subprocess.check_output(["git", "rev-parse", spec], text=True).strip()
    gate = read(OLD / "GATE_FREEZE.json")
    assets = [gate["C1_thresholds"], *gate["score_assets"]]
    for item in assets:
        verify(item)
    manifest = entries()
    for row in manifest.values():
        for item in row.values():
            if item is not None:
                verify(item)
    assert manifest["pilot_fi0"] == manifest["dev_fi0"]
    return checkpoint("PINS", revision=REV, copies=rows, dependencies=dependencies, cases=manifest,
                      grade_assets=assets, alias={"dev_fi0": "pilot_fi0"},
                      patch=pin(OUT / "PORT.patch"))
