"""Check step 1929's frozen reader and prepare the opened step 1933 inputs."""

from datetime import datetime, timezone
import json
import os
from shutil import copyfile
import subprocess
import sys

from cd1917_intake import ROOT, audit, awake, pin, read, write
from lf1927_inputs import BASE, BUILD, PATCH, WIDE, direct_cells, policy_for, same_bytes
from lf1927_run import grade

OUT = ROOT / "results/softties_1933_20261127"
WORK = OUT / "generated"
OLD = ROOT / "results/lowfloor_1929_20261127"
PLACEMENT = ROOT / "results/letterfloor_1927_20261127/FREEZE.json"
DECKS = ("FA-360", "FB-360")
ENGLISH = "EN1-600"
DECK_SOURCE = WORK / "dw1923_search.cpp"
G_SOURCE = WORK / "lw1929_search.cpp"
G_ENGINE = WORK / "lw1929_search"
ENGINE = WORK / "lw1933_search"
SOURCE = WORK / "lw1933_search.cpp"
START_UTC = "2026-11-27T14:49:39+00:00"
CPU_LIMIT = 7200


def setup():
    tmp = WORK / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    os.environ.update(TMPDIR=str(tmp), TEMP=str(tmp), TMP=str(tmp),
                      OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                      VECLIB_MAXIMUM_THREADS="1", MKL_NUM_THREADS="1",
                      PYTHONDONTWRITEBYTECODE="1")


def elapsed():
    return awake() - read(OUT / "START.json")["awake_origin"]


def checkpoint(label, **fields):
    value = dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                 awake_seconds=round(elapsed(), 3), **fields)
    write(OUT / f"{label}.json", value)
    print(label, value.get("status"), value["awake_seconds"], flush=True)


def begin(label, reserve=120):
    start = read(OUT / "START.json")
    deadline = start["awake_origin"] + start["hard_awake_seconds"] - reserve
    if awake() >= deadline:
        raise TimeoutError(f"Awake time exhausted before {label}")
    checkpoint(label + "_START", status="RUNNING", native_awake_deadline=deadline)
    return deadline


def copy_pinned(spec, target):
    original = ROOT / spec["path"]
    same_bytes(pin(original), spec)
    target.parent.mkdir(parents=True, exist_ok=True)
    copyfile(original, target)
    return pin(target)


def patch(source, delta, target):
    target.unlink(missing_ok=True)
    with delta.open("rb") as stream:
        subprocess.run(["patch", "-s", "-o", str(target), str(source)], stdin=stream,
                       cwd=ROOT, check=True, timeout=20)


def compile_engine(source, engine, deadline):
    subprocess.run([*BUILD, str(source), "-o", str(engine)], cwd=ROOT, check=True,
                   timeout=min(90, deadline - awake()))


def materials(deck):
    return tuple(read(WORK / "inputs" / f"{deck}.{field}.json")
                 for field in ("packet", "mask", "truth"))


def start_native(engine, path, directory, deadline, *, mode="first", cap=300):
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "native.log").open("w") as log:
        return subprocess.Popen([str(engine), mode, str(path), str(directory / "keys.jsonl"),
                                 str(directory / "search.json"), str(cap), "0", repr(deadline),
                                 str(directory / "unused.json")],
                                cwd=ROOT, stdout=log, stderr=log)


def finish_native(child, directory, deadline):
    try:
        if child.wait(timeout=max(0.1, deadline - awake() + 2)):
            raise RuntimeError(f"{directory.name}: {directory.joinpath('native.log').read_text()}")
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
    stats = read(directory / "search.json")
    keys = [json.loads(line) for line in (directory / "keys.jsonl").read_text().splitlines()]
    assert len(keys) == stats["keys"]
    return stats, keys


def intake():
    setup()
    if not (OUT / "START.json").exists():
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / "START.json", dict(utc=START_UTC, awake_origin=awake() - age,
                                     hard_awake_seconds=10800, solver_cpu_limit=CPU_LIMIT))
    deadline = begin("STAGE0")
    try:
        old = read(OLD / "FREEZE.json")
        patch(BASE, PATCH, DECK_SOURCE)
        patch(DECK_SOURCE, ROOT / "scripts/lw1929_search.patch", G_SOURCE)
        include = WORK / "lw1929_global.inc"
        copy_pinned(old["code"][1], include)
        same_bytes(pin(G_SOURCE), old["source"])
        compile_engine(G_SOURCE, G_ENGINE, deadline)
        same_bytes(pin(G_ENGINE), old["binary"])

        wide = read(WIDE)
        inputs, round_trips = {}, {}
        for deck in (*DECKS, ENGLISH):
            inputs[deck] = {}
            for field in ("packet", "mask", "truth"):
                target = WORK / "inputs" / f"{deck}.{field}.json"
                inputs[deck][field] = copy_pinned(wide["decks"][deck][field], target)
            packet, mask, truth = materials(deck)
            direct_cells(packet, mask, truth, 600 if deck == ENGLISH else 360)
            round_trips[deck] = audit(packet, truth)
        attempts = {}
        for deck, rung in ((DECKS[0], 360), (DECKS[1], 240)):
            tag = f"{deck}_R1_all_{rung}"
            path = WORK / "intake" / tag / "plant.G.txt"
            evidence = copy_pinned(old["wires"][tag]["files"]["plant"]["G"], path)
            child = start_native(G_ENGINE, path, path.parent, deadline, cap=60)
            stats, keys = finish_native(child, path.parent, deadline)
            assert stats["status"] == "KEY" and len(keys) == 1, stats
            packet, _, truth = materials(deck)
            scoring = grade(packet, truth, policy_for(packet, truth, "all"), keys[0])
            assert scoring["correct_letters"] == 1027 and scoring["messages_replayed"] == 9
            attempts[tag] = dict(stats=stats, grade=scoring, wire=evidence,
                                 witness=pin(path.parent / "keys.jsonl"))
        checkpoint("STAGE0", status="PASS", source=pin(G_SOURCE), binary=pin(G_ENGINE),
                   include=pin(include), baseline_freeze=pin(OLD / "FREEZE.json"),
                   inputs=inputs, known_key_round_trips=round_trips, attempts=attempts)
    except Exception as exc:
        checkpoint("STAGE0", status="FAIL", error=repr(exc))
        raise


if __name__ == "__main__":
    assert sys.argv[1:] == ["intake"]
    intake()
