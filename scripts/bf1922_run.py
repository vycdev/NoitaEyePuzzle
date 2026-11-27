"""Reproduce the synthetic W4 moved-position score pilot in the current clone."""

from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from cd1917_intake import ROOT, audit, awake, matched, pin, read, support, write
from cd1917_run import wire
from ft1578_runtime import environment

OUT = ROOT / "results/beamfreq_1922_20261127"
WORK = OUT / "generated"
CD = ROOT / "results/clampdfs_1917_20261127"
PI = ROOT / "results/posinfer_1920_20261127"
MS = ROOT / "results/menuseed_1921_20261127"
JM = ROOT / "results/jointmenu_1896_20261127"
LOCAL = ROOT / "generated/jointmenu_1896/inputs"
DECKS = ("FA-480", "FA-360", "FB-360")
CD_ENGINE = ROOT / "generated/clampdfs_1917/cd1917_search"
ENGINE = WORK / "bf1922_score"
BUILD = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
         "-I", str(WORK), "scripts/bf1922_score.cpp", "-o", str(ENGINE)]


def receipt(label):
    return OUT / f"bf1922_{label}.json"


def clock(label, **fields):
    start = read(receipt("START"))["start_awake"]
    elapsed = awake() - start
    timestamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    record = dict(utc=timestamp, awake_seconds=round(elapsed, 3), **fields)
    write(receipt(label), record)
    print(label, record.get("status"), record["awake_seconds"], flush=True)
    return record


def begin(stage, stage_limit):
    elapsed = clock(f"{stage}_START", status="STARTED", stage_awake_limit=stage_limit)
    assert elapsed["awake_seconds"] < 10_800, "Run awake cap"
    return end_for(stage)


def end_for(stage):
    start = read(receipt("START"))["start_awake"]
    stage_start = read(receipt(f"{stage}_START"))
    return start + min(10_800, stage_start["awake_seconds"] + stage_start["stage_awake_limit"])


def verify(spec, path=None):
    path = ROOT / spec["path"] if path is None else path
    assert path.resolve().is_relative_to(ROOT), path
    actual = pin(path)
    assert all(actual[field] == spec[field] for field in ("bytes", "sha256")), actual
    return actual


def load_case(tag):
    specs = read(PI / "pi1920_FREEZE.json")["inputs"][tag]
    paths = {kind: LOCAL / Path(specs[kind]["path"]).name for kind in ("packet", "truth")}
    pins = {kind: verify(specs[kind], path) for kind, path in paths.items()}
    return read(paths["packet"]), read(paths["truth"]), pins


def frequency_order(packet):
    counts = Counter(letter for row in packet["crib"] for letter in row if letter is not None)
    fixed = {0} | {row for row, _ in packet.get("moves", [])}
    order = sorted(set(range(packet["a"])) - fixed, key=lambda row: (-counts[row], row))
    return order, [counts[row] for row in range(packet["a"])]


def make_wire(path, packet, reset, supplied):
    policy = [(0, supplied[row]) if row in supplied else (-1, [])
              for row in range(packet["a"])]
    wire(path, packet, reset, policy)
    return path


def shuffle_case(tag, packet):
    spec = read(PI / "pi1920_FREEZE.json")["inputs"][f"{tag}-shuffle"]["packet"]
    if tag == "FA-480":
        path = ROOT / spec["path"]
        actual = verify(spec, path)
        control = read(path)
    else:
        import cp1876_pilot as ties
        import cr1413_prepare
        import ctw1873_practice as geometry
        import fl1887_intake as ladder
        from ft1578_runtime import write as archive_write

        archive = read(JM / "jm1896_INTAKE.json")
        detector = ROOT / archive["detector"]["path"]
        windows = LOCAL / "jm1896_FA.windows.json"
        verify(archive["detector"], detector)
        verify(archive["decks"]["FA"]["windows"], windows)
        with patch.object(geometry, "DETECTOR", detector), patch.object(
                cr1413_prepare, "matched_null", ladder.shuffle_with_fixed_messages):
            control, _ = ties.shuffle(packet, read(windows), ladder.seed("FA", "shuffle"))
        path = WORK / "bf1922_FA-360-shuffle.packet.json"
        archive_write(path, control)
        actual = verify(spec, path)
    return control, dict(packet=actual, byte_identical=True, changed_glyphs=matched(packet, control))


def execute(args, end, timeout=None):
    left = end - awake()
    assert left > 0, "Stage awake cap"
    subprocess.run([str(value) for value in args], cwd=ROOT, check=True,
                   timeout=min(left, timeout) if timeout else left)


def replay(tag, rows, archive, end):
    packet, truth, _ = load_case(tag)
    old = read(archive)
    supplies = {row: support(truth["T"][row]) for row in rows}
    puzzle = make_wire(WORK / f"bf1922_{tag}_replay.txt", packet, truth["q"], supplies)
    input_pin = verify(old["input"], puzzle)
    keys = WORK / f"bf1922_{tag}_replay.jsonl"
    native = WORK / f"bf1922_{tag}_replay.json"
    execute([CD_ENGINE, "first", puzzle, keys, native, 120, 0, end,
             WORK / f"bf1922_{tag}_unused.json"], end)
    native_result = read(native)
    assert native_result["status"] == "KEY"
    for field in ("nodes", "unique_reads", "max_reads", "max_static_routes_matched"):
        assert native_result[field] == old["engine"][field], field
    witness_pin = verify(old.get("witness", old.get("key")), keys)
    key = json.loads(keys.read_text())
    assert key["q"] == truth["q"]
    assert all(support(key["T"][row]) == slots for row, slots in supplies.items())
    physical = audit(packet, key)
    assert physical["messages"] == 9 and physical["letters"] == 1027
    differences = [[body, tick] for body, (inferred, planted) in
                   enumerate(zip(key["plaintext"], truth["plaintext"], strict=True))
                   for tick, (got, want) in enumerate(zip(inferred, planted, strict=True)) if got != want]
    return dict(tag=tag, source=pin(archive), puzzle=input_pin, witness=witness_pin,
                supplied_rows=rows, correct_letters=1027-len(differences), differences=differences,
                native_status=native_result["status"], cpu_seconds=native_result["solver_cpu_seconds"],
                arc_trials=native_result["nodes"], replay=physical)


def intake():
    end = end_for("STAGE0") if receipt("STAGE0_START").exists() else begin("STAGE0", 1200)
    cd = read(CD / "cd1917_FREEZE.json")
    pi = read(PI / "pi1920_FREEZE.json")
    ms = read(MS / "ms1921_STAGE0.json")
    assert cd["engine_version"] == "cd1917-v1" and pi["version"] == "pi1920-v1"
    verified = {item["path"]: verify(item) for item in (
        *ms["freeze_receipts"], *cd["sources"], cd["binary"], cd["checks"], cd["intake"],
        *pi["source"], pi["binary"], pi["inner_source"], pi["instrumented_inner"],
        pi["checks"], pi["intake"], pi["diagnostic"],
    )}
    checks = {}
    for tag in DECKS:
        packet, truth, pins = load_case(tag)
        order, counts = frequency_order(packet)
        checks[tag] = dict(inputs=pins, frequency_order=order, frequency_counts=counts,
                           planted_replay=audit(packet, truth))
        make_wire(WORK / f"bf1922_{tag}_free.txt", packet, truth["q"], {})
        if tag != "FB-360":
            control, shuffle_pin = shuffle_case(tag, packet)
            checks[tag]["shuffle"] = shuffle_pin
            make_wire(WORK / f"bf1922_{tag}_shuffle_free.txt", control, truth["q"], {})
    p480 = replay("FA-480", list(range(27)), CD / "cd1917_P_FA-480_DECISION.json", end)
    archive360 = MS / "ms1921_FA-360-20_DECISION.json"
    rows360 = checks["FA-360"]["frequency_order"][:20]
    assert sorted(rows360) == read(archive360)["supplied_rows"]
    p360 = replay("FA-360", rows360, archive360, end)
    assert (p480["correct_letters"], p360["correct_letters"]) == (1027, 1021)
    clock("STAGE0_REPLAYS", status="PASS", verified=verified, plant_inputs=checks, replays=[p480, p360])


if __name__ == "__main__":
    environment(WORK / "bf1922_tmp")
    if sys.argv[1] == "intake":
        intake()
