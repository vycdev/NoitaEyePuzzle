"""Invoke the pinned grader with a sealed local output and the allowed answer."""

import ctypes
from pathlib import Path
import runpy
import sys

import gp1581_runtime as runtime
from lg1603_diagnose import answer_path
from lg1603_runtime import OLD, OUT, ROOT, WORK, assert_pin
from gp1581_grade import grade_plant
from fm1577_common import read, write


def grade(output, cell, rung, source, seal_path):
    answer = answer_path(cell.removesuffix("-shuffle"))
    old_preflight = read(OLD / "STAGE0.json")
    grader = ROOT / "scripts/gp1581_grade.py"
    assert_pin(grader, old_preflight["grader"])
    evaluator = ROOT.with_name("NoitaEyePuzzle-lane3") / runtime.OUT.relative_to(ROOT)
    original_read = runtime.read
    stage = original_read(evaluator / "STAGE1.json")
    root = cell.removesuffix("-shuffle")
    answer_pin = stage["answers"][root] | {"path": str(answer)}
    packet_pin = old_preflight["packet_copies"][cell]
    assert_pin(source, packet_pin)
    assert_pin(source, stage["packets"][cell])
    runtime.WORK = WORK

    def adapted_read(path):
        path = Path(path)
        if path == runtime.OUT / "STAGE1.json":
            return {"packets": {cell: packet_pin}, "answers": {root: answer_pin}}
        record = original_read(path)
        if str(rung) not in record.get("known_letter_masks", {}) and path == source:
            record["known_letter_masks"]["960"] = [
                cut + (len(body)-cut)//2 for cut, body in
                zip(record["known_letter_masks"]["899"], record["ciphertext"], strict=True)]
            assert sum(record["known_letter_masks"]["960"]) == 960
        return record

    runtime.read = adapted_read
    sys.argv = [str(grader), "grade", *map(str, (source, answer, seal_path, rung, output))]
    runpy.run_path(str(grader), run_name="__main__")
    report = original_read(output)
    write(output, dict(status="PASS", **report))


def additional(output, packet_path, answer_path, candidate):
    packet, answer = read(packet_path), read(answer_path)
    key = read(candidate).get("certificate")
    cuts = [row.index(None) if None in row else len(row) for row in packet["crib"]]
    assert sum(cuts) == 960
    data = packet | {"kind": "plant", "reader_condition": "floor",
                     "known_letter_masks": {"960": cuts}}
    result = grade_plant(data, answer, key, key["plaintext"] if key else None, 960)
    write(output, dict(status="PASS", **result))


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, _, action, *args = sys.argv[1:]
    if action == "grade":
        cell, rung, source, seal = args
        grade(Path(output), cell, int(rung), Path(source), Path(seal))
    else:
        assert action == "additional"
        additional(Path(output), *map(Path, args))
