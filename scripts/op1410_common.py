"""Input pins and local runtime for the OPENROW38 synthetic study."""

import ast
import ctypes
import datetime as dt
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "generated/op1410"
R = ROOT / "results/openrow38_1410_20261118"
OLD = ROOT / "generated/bb1406"
BUILD = ROOT / "results/bankbuild_1406_20261118"
BANKS_TOOL = ROOT / "generated/bp1400/banks_tool"
TAGS = ("EN_c", "Q25_EN", "Q25_FI")
ROW_EXTRA_CAP = 16384
BANK_MULTIPLIER = 3

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"
for name in ("TMPDIR", "TEMP", "TMP"):
    os.environ[name] = str(G / "tmp")
for name in ("CLANG_MODULE_CACHE_PATH", "XDG_CACHE_HOME"):
    os.environ[name] = str(G / "cache")
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def extract(filename, names, namespace):
    path = ROOT / "scripts" / filename
    definitions = [node for node in ast.parse(path.read_text()).body
                   if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in definitions} == set(names)
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), "exec"), namespace)


extract("tq1283_common.py", {"readers", "inverse", "defect", "legal", "encrypt", "decrypt",
                             "certificate"}, globals())
extract("tq1283_child.py", {"native_input"}, globals())
extract("ln1350_run.py", {"prefix"}, globals())
extract("rb1388_run.py", {"serialize"}, globals())
extract("lb1370_run.py", {"bankread", "bankwrite", "physical"}, globals())
extract("bb1406_run.py", {"priority", "budget_bank"}, globals())


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return json.loads(Path(path).read_text())


def write(path, data):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


def checkpoint(name, **data):
    elapsed = awake() - read(R / "START.json")["start_awake"]
    row = dict(utc=utc(), awake_seconds=elapsed, remaining_awake_seconds=14400 - elapsed, **data)
    write(R / (name + ".json"), row)
    print(name, f"{elapsed:.3f} awake seconds", flush=True)
    if elapsed >= 14400:
        raise TimeoutError("Four-hour awake limit")
    return row


def pin(path):
    path = Path(path)
    assert path.is_relative_to(ROOT)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return dict(path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size, sha256=digest)


def check_pin(spec):
    path = ROOT / spec["path"]
    assert pin(path) == spec, spec["path"]
    return path


def run(args, label, cap):
    began = awake()
    remaining = read(R / "START.json")["start_awake"] + 14400 - began
    if remaining <= 0:
        raise TimeoutError(label)
    log = G / "tmp" / f"{label}.log"
    with log.open("w") as output:
        result = subprocess.run(args, cwd=ROOT, stdout=output, stderr=subprocess.STDOUT,
                                timeout=min(cap, remaining), check=False)
    if result.returncode:
        raise RuntimeError((label, result.returncode, log.read_text()[-3000:]))
    return awake() - began


@lru_cache
def study_inputs():
    saved = read(BUILD / "SAVED_INPUTS.json")["cases"]
    outlook = {row["case"]: row for row in read(BUILD / "OUTLOOK_INPUTS.json")["cases"]}
    handoff = read(ROOT / "results/bank2_1358_20261117/FRESH_HANDOFF.json")["cases"]
    diagnostic = next(row for row in handoff if row["tag"] == "EN_c")
    inputs = {}
    for tag in TAGS:
        case = read(BUILD / f"BUILD_{tag}.json")
        bridge = case["variants"]["bridge"]
        inputs[tag] = {
            "packet": saved[tag]["packet"] if tag in saved else outlook[tag]["packet"],
            "pool": saved[tag]["pool"] if tag in saved else case["pool"],
            "answer": diagnostic["answer_seal"] if tag == "EN_c" else outlook[tag]["answer"],
            "frozen": case["frozen"]["bank"],
            "core": pin(OLD / "banks" / f"{tag}_core.bank"),
            **{name: bridge[name] for name in ("bank", "rank_order", "provisional_bank",
                                               "filtered_bank")},
        }
    return inputs


def known_prefixes(packet):
    prefixes = []
    for text, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
        assert len(text) == len(cipher)
        length = next((i for i, value in enumerate(text) if value is None), len(text))
        assert all(value is None for value in text[length:])
        prefixes.append((text[:length], cipher[:length]))
    return prefixes


def verified_answer(packet, spec):
    answer = read(check_pin(spec))
    key, text = answer["key"], answer["plaintext"]
    assert certificate(packet, key, text)
    assert physical(text, key, packet["n"]) == packet["ciphertext"]
    return answer
