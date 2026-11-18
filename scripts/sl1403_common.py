"""Shared clock, artifact pins, and frozen puzzle functions for SELECT38."""
import ast
from datetime import datetime, timezone
import hashlib
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "generated/sl1403"
R = ROOT / "results/select38_1403_20261118"
FLOOR = -2.46
MARGIN = .00533242767891994
MIN_CORRECT = 1007

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
os.environ.update(TMPDIR=str(G / "tmp"), TEMP=str(G / "tmp"), TMP=str(G / "tmp"),
                  XDG_CACHE_HOME=str(G / "cache"), PYTHONDONTWRITEBYTECODE="1")

import numpy as np


def read(path):
    return json.loads(Path(path).read_text())


def write(path, data):
    path = Path(path)
    pending = path.with_suffix(path.suffix + ".tmp")
    pending.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    pending.replace(path)


def utc():
    return datetime.now(timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def pin(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                bytes=path.stat().st_size, sha256=digest)


def verify(spec, path=None):
    path = Path(path) if path is not None else ROOT / spec["path"]
    actual = pin(path)
    assert (actual["bytes"], actual["sha256"]) == (spec["bytes"], spec["sha256"]), (actual, spec)
    return path


def stop_at(stage):
    start = read(R / "START.json")
    begin = R / f"STAGE{stage}_BEGIN.json"
    return min(start["start_awake"] + start["hard_awake_seconds"],
               read(begin)["deadline"] if begin.exists() else float("inf"))


def clock(label, stage=None):
    now = awake()
    start = read(R / "START.json")
    fields = dict(utc=utc(), awake_seconds=now-start["start_awake"],
                  free_bytes=shutil.disk_usage(ROOT).free)
    with (R / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(dict(label=label, **fields)) + "\n")
    deadline = stop_at(stage) if stage is not None else start["start_awake"] + start["hard_awake_seconds"]
    if now >= deadline:
        raise TimeoutError((label, now, deadline))
    return fields


def begin(stage, seconds):
    path = R / f"STAGE{stage}_BEGIN.json"
    if not path.exists():
        fields = clock(f"Stage {stage} begin")
        write(path, dict(deadline=awake()+seconds, budget_seconds=seconds, **fields))
    return clock(f"Stage {stage} dispatch", stage)


def git(*args):
    return subprocess.check_output(["git", *map(str, args)], cwd=ROOT, timeout=60).strip()


def pushed(path):
    spec = pin(path)
    git("fetch", "origin", "main")
    commit = git("log", "-1", "--format=%H", "--", spec["path"]).decode()
    assert commit and git("rev-parse", "origin/main")
    git("merge-base", "--is-ancestor", commit, "origin/main")
    raw = git("show", f"origin/main:{spec['path']}") + b"\n"
    assert hashlib.sha256(raw).hexdigest() == spec["sha256"], spec
    return commit


def extract(filename, names, namespace=None):
    path = ROOT / "scripts" / filename
    nodes = [node for node in ast.parse(path.read_text()).body
             if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"),
         globals() if namespace is None else namespace)


extract("tq1283_common.py", {"readers", "inverse", "defect", "legal", "encrypt", "decrypt", "certificate"})
extract("lb1370_run.py", {"bankread", "physical"})
extract("fb1385_run.py", {"parse_input"})
extract("bp1400_run.py", {"flat", "key_tuple", "matrix", "scores", "sha", "verify_batch"})
extract("mc1383_run.py", {"applyrule"})


def roundtrip(packet, witness):
    key = witness.get("key", witness)
    text = witness["plaintext"]
    assert len(text) == len(packet["ciphertext"]) == 9
    assert sum(map(len, text)) == 1027
    assert certificate(packet, key, text)
    assert physical(text, key, packet["n"]) == packet["ciphertext"]
    return witness
