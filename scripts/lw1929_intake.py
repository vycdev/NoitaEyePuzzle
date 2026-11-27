"""Rebuild and replay the step 1923 chronological reader in step 1929 storage."""

from datetime import datetime, timezone
import os
from pathlib import Path
from shutil import copyfile
import subprocess

from cd1917_intake import ROOT, audit, awake, pin, read, write
from lf1927_inputs import BASE, BUILD, PATCH, PREVIOUS, direct_cells, same_bytes

OUT = ROOT / "results/lowfloor_1929_20261127"
WORK = OUT / "generated"
PRIOR = ROOT / "results/letterfloor_1927_20261127"
PLANTS = ("FA-360", "FB-360")
ENGLISH = "EN1-600"


def checkpoint(label, **fields):
    value = dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                 awake_seconds=round(awake() - read(OUT / "START.json")["awake_origin"], 3),
                 **fields)
    write(OUT / f"{label}.json", value)
    print(label, value.get("status", ""), value["awake_seconds"], flush=True)


def begin(label):
    start = read(OUT / "START.json")
    deadline = start["awake_origin"] + start["hard_awake_seconds"] - 120
    if awake() >= deadline:
        raise TimeoutError(f"Awake time exhausted before {label}")
    checkpoint(label + "_START", status="RUNNING", native_deadline=deadline)
    return deadline


def local_env():
    local_tmp = str(WORK / "tmp")
    Path(local_tmp).mkdir(parents=True, exist_ok=True)
    os.environ.update(TMPDIR=local_tmp, TEMP=local_tmp, TMP=local_tmp,
                      OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")


def input_path(case, field):
    return WORK / "inputs" / f"{case}.{field}.json"


def materials(case):
    return tuple(read(input_path(case, field)) for field in ("packet", "mask", "truth"))


def compile_source(source, binary, deadline):
    subprocess.run([*BUILD, str(source), "-o", str(binary)], cwd=ROOT, check=True,
                   timeout=min(70, deadline - awake()))


def main():
    local_env()
    deadline = begin("STAGE0")
    retention = read(PREVIOUS / "dw1923_RETENTION.json")
    source = WORK / "dw1923_search.cpp"
    binary = WORK / "dw1923_search"
    with PATCH.open("rb") as delta:
        subprocess.run(["patch", "-s", "-o", str(source), str(BASE)], stdin=delta,
                       cwd=ROOT, check=True, timeout=20)
    compile_source(source, binary, deadline)
    same_bytes(pin(source), retention["source"])
    same_bytes(pin(binary), retention["binary"])
    historic = read(PRIOR / "FREEZE.json")
    stage0 = read(PRIOR / "STAGE0.json")
    inputs, audited = {}, {}
    (WORK / "inputs").mkdir(exist_ok=True)
    for case in (*PLANTS, ENGLISH):
        inputs[case] = {}
        for field in ("packet", "mask", "truth"):
            reference = PRIOR / "generated" / f"{case}.{field}.json"
            target = input_path(case, field)
            same_bytes(pin(reference), stage0["inputs"][case][field])
            copyfile(reference, target)
            inputs[case][field] = pin(target)
        if case in PLANTS:
            packet, mask, truth = materials(case)
            direct_cells(packet, mask, truth, 360)
            audited[case] = audit(packet, truth)
    attempts = {}
    import json
    for rung in (360, 240):
        tag = f"FA-360_R1_all_{rung}"
        spec = historic["wires"][tag]["files"]["plant"]
        original = ROOT / spec["path"]
        wire = WORK / f"baseline_{rung}.txt"
        same_bytes(pin(original), spec)
        copyfile(original, wire)
        result = WORK / f"baseline_{rung}.json"
        keys = WORK / f"baseline_{rung}.jsonl"
        subprocess.run([str(binary), "first", str(wire), str(keys), str(result),
                        "10", "0", repr(deadline), str(WORK / "unused.json")],
                       cwd=ROOT, check=True, timeout=deadline - awake())
        stats = read(result)
        if rung == 360:
            key, = [json.loads(line) for line in keys.read_text().splitlines()]
            assert stats["status"] == "KEY" and stats["nodes"] == 307
            packet, _, truth = materials("FA-360")
            assert key["plaintext"] == truth["plaintext"]
            assert audit(packet, key)["messages"] == 9
        else:
            assert stats["status"] == "CAPPED" and stats["solver_cpu_seconds"] >= 9.95
            assert stats["keys"] == 0 and 1_000_000 <= stats["nodes"] <= 100_000_000
        attempts[rung] = dict(stats=stats, wire=pin(wire), witness=pin(keys))
    checkpoint("STAGE0", status="PASS", retention=pin(PREVIOUS / "dw1923_RETENTION.json"),
               compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
               source=pin(source), binary=pin(binary), inputs=inputs, known_key_round_trips=audited,
               archived_freeze=pin(PRIOR / "FREEZE.json"), attempts=attempts)


if __name__ == "__main__":
    main()
