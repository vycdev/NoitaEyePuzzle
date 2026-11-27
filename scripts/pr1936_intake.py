"""Replay the digest-pinned synthetic W4 intake for step 1936."""

from datetime import datetime, timezone
from functools import partial
import json
from pathlib import Path
import shutil
import subprocess
from unittest.mock import patch

from pysat import __version__ as pysat_version

import ff1926_run as reader
from cd1917_intake import audit
from fr1930_run import expand, part_times
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write


OUT = ROOT / "results/prefixrel_1936_20261127"
WORK = OUT / "generated"
LANE2 = ROOT.parent / "NoitaEyePuzzle-lane2"
FR = Path("results/frontiers_1930_20261127")
FF = Path("results/frontierfirst_1926_20261127")
SJ = Path("results/sealjm_1902_20261127")
FREEZE_COMMIT = "7bd0ba818"
START_UTC = datetime.fromisoformat("2026-11-27T15:19:00+00:00")


def folder(label):
    path = WORK / label
    path.mkdir(parents=True, exist_ok=True)
    return path


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    result = dict(utc=utc(), awake_seconds=round(awake() - start["awake_origin"], 3), **fields)
    write(OUT / f"{label}.json", result)
    print(label, result["status"], result["awake_seconds"], flush=True)
    return result


def begin(stage):
    start = read(OUT / "START.json")
    deadline = start["awake_origin"] + start["hard_awake_seconds"]
    if awake() >= deadline:
        raise TimeoutError(f"{stage} awake limit")
    checkpoint(stage + "_START", status="RUNNING", disk_free_bytes=free_disk(), deadline=deadline)
    return deadline


def stage_copy(spec):
    source = LANE2 / spec["path"]
    verify(spec, source)
    target = folder("inputs") / source.name
    if not target.exists():
        shutil.copy2(source, target)
    verify(spec, target)
    return target


def replay_intake(end):
    freeze = json.loads(subprocess.check_output(
        ["git", "show", f"{FREEZE_COMMIT}:{FR}/FREEZE.json"], cwd=ROOT))
    assert freeze["version"] == "ff1930-v2"
    assert read(ROOT / FR / "FREEZE.json") == freeze
    code = [verify(spec) for spec in freeze["code"]]
    frontier = stage_copy(freeze["native"])
    finish = stage_copy(freeze["inherited_binary"])
    assert pysat_version == read(ROOT / reader.JM / "jm1896_FREEZE.json")["solver"]["pysat_version"]
    old = read(ROOT / FF / "ff1926_FREEZE.json")
    cases = {"FA-480": old["cases"]["FA-480"], "S3": freeze["cases"]["S3"]}
    proof = {}
    for tag, case in cases.items():
        free_disk()
        packet_path, menu_path = (stage_copy(case[name]) for name in ("packet", "menu"))
        packet, menu = read(packet_path), read(menu_path)
        historical = read(ROOT / FR / {
            "FA-480": "CONTROL_FA-480.json", "S3": "FROZEN_S3.json"}[tag])["result"]
        if tag == "FA-480":
            known_key = read(stage_copy(reader.answer_spec(tag)))
            known_replay = audit(packet, known_key)
            assert (known_replay["messages"], known_replay["letters"]) == (9, 1027)
        finish_with_pinned_binary = partial(reader.finish, engine=finish)
        with patch.multiple(reader, ENGINE=frontier, folder=folder, finish=finish_with_pinned_binary):
            with patch("ff1926_intake.folder", folder):
                result, key = reader.decode_case(packet, menu, f"intake_{tag}", 1500, end)
        assert result["status"] == historical["status"]
        for actual, expected in zip(result["rungs"], historical["rungs"], strict=True):
            for field in ("d", "dropped", "prefix_lengths", "active_rows", "menu_status",
                          "menu_reason", "sat_calls", "width"):
                assert actual[field] == expected[field], (tag, field, actual[field], expected[field])
            for field in ("prefix_packet", "prefix_menu"):
                verify(expected[field], ROOT / actual[field]["path"])
        case_proof = dict(status=result["status"], cpu_seconds=part_times(result),
                          inputs=case, rung_count=len(result["rungs"]))
        if tag == "FA-480":
            assert key == expand(historical["replay_key"], packet)
            grade = reader.grade(packet, key, known_key)
            assert grade["read"] and grade["correct_letters"] == 1026
            case_proof.update(grade=grade, historical_key_equal=True, known_key_replay=known_replay)
        else:
            assert key is None and result["status"] == "KEYLESS_PREFIX_LADDER"
            case_proof.update(rung_reasons=[r["menu_reason"] for r in result["rungs"]])
        proof[tag] = case_proof
        checkpoint("INTAKE_" + tag, **case_proof)
    return dict(freeze_commit=FREEZE_COMMIT, source=code, frontier=pin(frontier), finish=pin(finish),
                pysat_version=pysat_version, cases=proof)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    environment(folder("tmp"))
    start = OUT / "START.json"
    if not start.exists():
        elapsed = (datetime.now(timezone.utc) - START_UTC).total_seconds()
        write(start, dict(utc=START_UTC.isoformat(), awake_origin=awake() - elapsed,
                          hard_awake_seconds=14400, step=1936, max_solver_workers=1,
                          clock="CLOCK_UPTIME_RAW, conservatively anchored to the initial UTC check",
                          initial_disk_free_bytes=free_disk()))
    try:
        end = begin("STAGE0")
        proof = replay_intake(end)
    except Exception as error:
        checkpoint("STAGE0", status="STOP", error=repr(error))
        raise
    checkpoint("STAGE0", status="PASS", **proof)


if __name__ == "__main__":
    main()
