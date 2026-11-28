"""Verify the frozen baseline and replay one archived synthetic practice read."""
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys

import pysolvers

from ft1578_runtime import ROOT, environment, free_disk, interruptible, pin, read, verify, write
from jl1966_cases import at_zero
from jl1966_run import compiler_version
from jc1962_cases import replay
from nj2009_runtime import BUILD, OUT, WORK, checkpoint, run_jobs, stage

OLD = ROOT / "results/joinlow_1966_20261128"
FRESH = ROOT / "results/seedjoin_1999_20261128"
LANE1 = ROOT.with_name("NoitaEyePuzzle")


def rebuild(plan):
    for spec in [*plan["source"], plan["build"]["base"], plan["frame"]]:
        verify(spec)
    assert (sys.version, version("python-sat"), version("scipy"), compiler_version()) == (
        plan["python"], plan["python_sat"], plan["scipy"], plan["compiler"])
    binary = verify(plan["backend_binary"], Path(pysolvers.__file__))
    launcher = BUILD / "jl1966_limit"
    library = BUILD / "mf1956_vm.dylib"
    archive_library = LANE1 / OLD.relative_to(ROOT) / "generated" / library.name
    for command in (
        ["clang", "-O2", "scripts/jl1966_limit.c", "-o", str(launcher)],
        ["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY", "scripts/sh1723_limit.c",
         f"-Wl,-install_name,{archive_library}", "-o", str(library)],
    ):
        free_disk()
        subprocess.run(command, check=True, timeout=60)
    return dict(launcher=verify(plan["build"]["launcher"], launcher),
                guard=verify(plan["build"]["guard"], library), backend=binary,
                source_count=len(plan["source"]))


def doubles(ciphertext):
    return [sum(a == b for a, b in zip(line, line[1:])) for line in ciphertext]


def archive_packet(bundle, name, depth):
    source = f"{name}/plant"
    return bundle["bodies"][source] | {"pattern": [line[:depth] for line in
                                  bundle["patterns"][f"36/{source}"]]}


def intake():
    deadline = stage("STAGE0")
    freeze_path = FRESH / "FREEZE.json"
    plan = read(freeze_path)
    build = rebuild(plan)
    base = read(OLD / "FREEZE.json")
    bundle_path = OLD / "PRACTICE_PACKETS.json"
    verify(base["practice_packets"], bundle_path)
    bundle = read(bundle_path)
    archive_receipt = read(OLD / "K36_v2.json")["cases"]["FI1"]
    replay_dir = WORK / "archive36"
    replay_dir.mkdir()
    path = replay_dir / "input.json"
    write(path, archive_packet(bundle, "FI1", 36))
    verify(archive_receipt["input"], path)
    spec = archive_receipt["witnesses"]
    expected_path = LANE1 / spec["path"]
    verify(spec, expected_path)
    assert replay(at_zero(read(path)), read(expected_path)[0]) == 9
    result = run_jobs({"archive-FI1": (path, "A", 900)}, deadline)["archive-FI1"]
    assert result["status"] == "KEY" and result["reencrypted_messages"] == 9
    verify(spec, ROOT / result["witnesses"]["path"])
    fresh_path = FRESH / "FRESH_PACKETS.json"
    verify(read(FRESH / "FRESH_DRAWS.json")["packet_bundle"], fresh_path)
    historical = {
        "1966_dev": {tag: doubles(data["ciphertext"]) for tag, data in bundle["bodies"].items()},
        "1999_fresh": {tag: doubles(data["ciphertext"]) for tag, data in read(fresh_path).items()},
    }
    eye_path = ROOT / "results/noadj_1775_20261125/STAGE0.json"
    eye_receipt = read(eye_path)
    assert eye_receipt["eye"]["doubles"] == 0 and eye_receipt["adjacent_pairs"] == 1018
    frame = read(ROOT / plan["frame"]["path"])["framing"]
    assert sum(length - 1 for length in frame["lengths"]) == 1018
    checkpoint("STAGE0", "PASS", build=build, replay=result, baseline_freeze=pin(freeze_path),
               historical_counts=historical, fact79=dict(doubles=0, pairs=1018, source=pin(eye_path)))


if __name__ == "__main__":
    environment(WORK)
    interruptible()
    try:
        intake()
    except Exception as error:
        checkpoint("STAGE0", "FAIL", error=repr(error))
        raise
