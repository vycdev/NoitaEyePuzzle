"""Invoke the pinned 1581 grade CLI with the frozen 960 mask and paths."""

from pathlib import Path
import runpy
import subprocess
import sys

import gp1581_runtime as runtime
from sg1601_crib_export import CUTS, OUT, ROOT, VAULT, WORK
from sg1601_run import OLD, ORDER, checkpoint, deadline
from fm1577_common import awake


def grade(cell):
    assert cell in ORDER
    assert awake() < deadline()
    grader = ROOT / "scripts/gp1581_grade.py"
    seal_path = OUT / "SEAL.json"
    committed = subprocess.check_output(["git", "show", f"origin/main:{seal_path.relative_to(ROOT)}"], cwd=ROOT)
    assert seal_path.read_bytes() == committed
    preflight = runtime.read(OUT / "STAGE0.json")
    assert runtime.pin(grader) == preflight["grader"]
    legacy = runtime.OUT
    evaluator = ROOT.with_name("NoitaEyePuzzle-lane3") / legacy.relative_to(ROOT)
    assert runtime.same_bytes(runtime.pin(legacy / "PLAN.md"), preflight["plans"]["1581"])
    lane_receipt = runtime.read(evaluator / "STAGE1.json")
    packet = OLD / f"{cell}.json"
    expected = preflight["packet_copies"][cell]
    assert runtime.pin(packet) == expected
    assert runtime.same_bytes(expected, lane_receipt["packets"][cell])
    root = cell.removesuffix("-shuffle")
    answer = VAULT / f"sealed/{root}.answer.json"
    answer_pin = lane_receipt["answers"][root] | {"path": str(answer)}
    destination = WORK / "grades" / f"{cell}.json"
    destination.parent.mkdir(exist_ok=True)
    original_read = runtime.read

    def adapted_read(path):
        path = Path(path)
        if path == legacy / "STAGE1.json":
            return {"packets": {cell: expected}, "answers": {root: answer_pin}}
        record = original_read(path)
        if path == packet:
            cuts = tuple(cut + (len(body) - cut) // 2 for cut, body in
                         zip(record["known_letter_masks"]["899"], record["ciphertext"], strict=True))
            assert cuts == CUTS
            record["known_letter_masks"]["960"] = list(cuts)
        return record

    runtime.WORK = WORK
    runtime.read = adapted_read
    sys.argv = [str(grader), "grade", *map(str, (packet, answer, seal_path, sum(CUTS), destination))]
    runpy.run_path(str(grader), run_name="__main__")
    return original_read(destination)


if __name__ == "__main__":
    cell, = sys.argv[1:]
    result = grade(cell)
    checkpoint(f"GRADE_{cell}", cell=cell, **result)
