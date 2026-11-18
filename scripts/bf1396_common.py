"""Task-local helpers for the BANKFINISH synthetic puzzle experiments."""
import ast
import collections
import ctypes
import datetime as dt
import gzip
import fcntl
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import resource
import shutil
import signal
import struct
import subprocess
import sys
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "generated/bf1396"
R = ROOT / "results/bankfinish_1396_20261118"
OLD = ROOT / "generated/rb1388"
RB = ROOT / "results/bankrebuild_1388_20261117"
FB = ROOT / "generated/fb1385"
FR = ROOT / "results/freqbank_1385_20261117"
BR = ROOT / "generated/br1376"
NG = ROOT / "generated/ng1381"
MC = ROOT / "results/multicert_1383_20261117"
BANK2 = ROOT / "results/bank2_1358_20261117"
PY = sys.executable
MARGIN = .00533242767891994
FLOOR = -2.46
MIN_CORRECT = 1007

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
             "RAYON_NUM_THREADS", "UV_THREADPOOL_SIZE"):
    os.environ[name] = "1"
os.environ.update(TMPDIR=str(G / "tmp"), TEMP=str(G / "tmp"), TMP=str(G / "tmp"),
                  XDG_CACHE_HOME=str(G / "cache"), CLANG_MODULE_CACHE_PATH=str(G / "cache"),
                  PYTHONDONTWRITEBYTECODE="1")
ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
import numpy as np


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return json.loads(Path(path).read_text())


def write(path, data):
    path = Path(path)
    with path.with_suffix(path.suffix + ".tmp").open("w") as out:
        out.write(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    path.with_suffix(path.suffix + ".tmp").replace(path)


def pin(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                bytes=path.stat().st_size, sha256=digest)


def check_pin(spec):
    value = pin(ROOT / spec["path"])
    assert value["bytes"] == spec["bytes"] and value["sha256"] == spec["sha256"], ("PIN_MISMATCH", spec, value)
    return value


def event(name, **fields):
    with (R / (name + ".jsonl")).open("a") as out:
        out.write(json.dumps(dict(utc=utc(), **fields)) + "\n")


def clock(stage, launch=False, solver=False, **fields):
    elapsed = awake() - read(R / "START.json")["start_awake"]
    free = shutil.disk_usage(ROOT).free
    event("CLOCK", stage=stage, awake_seconds=elapsed, free_bytes=free, **fields)
    if launch or solver:
        assert free >= 6 << 30, "DISK_FLOOR"
    assert elapsed < 12600, "HARD_AWAKE_CAP"
    return elapsed


def checkpoint(name, **fields):
    write(R / (name + ".json"), dict(utc=utc(), awake_seconds=clock(name), **fields))


def defs(filename, names, ns=None):
    path = ROOT / "scripts" / filename
    nodes = [n for n in ast.parse(path.read_text()).body
             if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"),
         globals() if ns is None else ns)


defs("tq1283_common.py", {"readers", "inverse", "defect", "legal", "encrypt", "decrypt", "certificate"})
defs("tq1283_child.py", {"native_input", "parse"})
defs("ln1350_run.py", {"prefix"})
defs("lb1370_run.py", {"bankread", "bankwrite", "physical"})
defs("fb1385_run.py", {"parse_input", "brute_toy"})
defs("br1376_run.py", {"fullrows"})
defs("mc1383_run.py", {"applyrule"})
defs("rb1388_run.py", {"serialize", "scoring"})

_LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")


def rss(pid):
    data = ctypes.create_string_buffer(128)
    size = _LIBPROC.proc_pidinfo(pid, 4, 0, data, len(data))
    return struct.unpack_from("QQ", data.raw)[1] if size >= 16 else 0


def child_rows():
    path = R / "CHILDREN.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def child_completed(label):
    return any(row["label"] == label and row["event"] == "reap" and row["returncode"] == 0
               for row in child_rows())


def worker_slot():
    while True:
        for slot in range(2):
            fd = os.open(G / "tmp" / f"slot{slot}", os.O_CREAT | os.O_RDWR, 0o600)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                os.close(fd)
                continue
            return fd
        time.sleep(.5)

def timed(args, label, seconds):
    """Run one numerical child in this slot, with its own wall/awake watchdog."""
    fd = worker_slot()
    try:
        clock("LAUNCH_" + label, launch=True)
        return timed_in_slot(args, label, seconds, fd)
    finally:
        os.close(fd)


def timed_in_slot(args, label, seconds, fd):
    start = awake()
    log = G / "tmp" / (label + ".log")
    args = list(map(str, args))
    with log.open("w") as stream:
        child = subprocess.Popen(args, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                 start_new_session=True, pass_fds=(fd,))
        event("CHILDREN", event="launch", label=label, pid=child.pid, seconds=seconds, argv=args)
        try:
            while child.poll() is None:
                if awake() - start > seconds:
                    raise TimeoutError(label)
                if rss(child.pid) > 3 << 30:
                    raise RuntimeError("3 GiB RSS cap: " + label)
                try:
                    child.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if child.poll() is None:
                os.killpg(child.pid, signal.SIGKILL)
            child.wait()
            event("CHILDREN", event="reap", label=label, pid=child.pid,
                  elapsed=awake() - start, returncode=child.returncode)
    if child.returncode:
        raise RuntimeError((label, log.read_text()[-3000:]))
    return awake() - start


def opened_answer(tag):
    # These four named development plants were evaluated in 1372. A caller
    # must seal its own output before grading the two dropped 1388 cases.
    assert tag in {"FI_c", "EN_b", "EN_c", "FI_b"}
    item = next(row for row in read(BANK2 / "FRESH_HANDOFF.json")["cases"] if row["tag"] == tag)
    answer = ROOT / item["answer_seal"]["path"]
    assert answer.is_relative_to(ROOT / "generated")
    check_pin(item["answer_seal"])
    return read(answer)


def witnesses(output):
    path = Path(str(output) + ".texts.jsonl")
    if path.exists():
        with path.open() as stream:
            for line in stream:
                yield json.loads(line)


def flat(witness):
    return bytes(itertools.chain.from_iterable(witness["plaintext"]))


def grade_rules(texts, scores, old4, truth, null):
    result = {}
    for rule in ("R0", "R2"):
        idx = applyrule(rule, texts, scores, old4)
        correct = (int(np.count_nonzero(texts[idx] == np.frombuffer(truth, dtype=np.uint8)))
                   if idx is not None and truth is not None else None)
        result[rule] = dict(returned=idx is not None, correct=correct,
                            false_accept=bool(idx is not None and (null or correct < MIN_CORRECT)),
                            text_sha256=hashlib.sha256(texts[idx].tobytes()).hexdigest() if idx is not None else None,
                            order4=float(old4[idx]) if idx is not None else None)
    result["R2R0"] = dict(result["R2"] if result["R2"]["returned"] else result["R0"])
    return result


def select(records, packet, truth, null):
    texts = np.array([list(flat(r["witness"])) for r in records], dtype=np.uint8).reshape(-1, 1027)
    scores = np.array([r["witness"]["S_unknown_mean"] for r in records])
    old4 = scoring(texts, packet, 4)
    if len(scores):
        assert np.max(np.abs(scores - scoring(texts, packet, 5))) < 1e-9
    return grade_rules(texts, scores, old4, truth, null), old4, texts


def inputcopy(source, target, seconds, keepall=None, width=None):
    lines = Path(source).read_text().splitlines()
    header = lines[0].split()
    header[3] = str(seconds)
    lines[0] = " ".join(header)
    if keepall is not None:
        lines[-4] = str(int(keepall))
    if width is not None:
        lines[-1] = str(width)
    target.write_text("\n".join(lines) + "\n")
    return target


def native(binary, source, output, seconds, *args):
    output = Path(output)
    assert not output.exists() and not Path(str(output) + ".texts.jsonl").exists(), output
    timed([binary, source, output, *args], output.stem, seconds + 15)
    return read(output)
