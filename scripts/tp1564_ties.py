"""Use the unchanged 1560/1558 ciphertext-only repair and four-cell trim."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys

from tp1564_runtime import PYTHON, WORK, Job, checked, pin, read, write
import ug1560_followup as archived
from cr1413_common import definitions
from cr1558_rules import Evidence, pairs
from sc1409_replay_io import text_hash
from ug1560_worker import local_case

archived.WORK = WORK
archived.REPLAY = WORK / "replay"
GEOMETRY = archived.GEOMETRY


def derive(cases, deadline=None):
    jobs, inputs = [], {}
    for label, packet, seed in cases:
        ciphertext = local_case(packet).ciphertext
        path = WORK / "outputs" / f"{label}-cipher.json"
        repair = WORK / "outputs" / f"{label}-repair.json"
        write(path, ciphertext)
        inputs[label] = (ciphertext, repair, seed)
        jobs.append(Job(f"{label}-repair", archived.REPAIR_CAP,
                        (PYTHON, "-B", Path(__file__), path, repair, seed)))
    timings = checked(jobs, deadline)
    geometry = read(GEOMETRY)
    scope = dict(defaultdict=defaultdict, combinations=combinations)
    definitions(Path("scripts/tt1554_run.py"), {"partition", "support", "trimmed_core"}, scope)
    result = {}
    for label, (ciphertext, repair, seed) in inputs.items():
        raw = read(repair)
        timing = timings[f"{label}-repair"]
        timing["solver_conflicts"] = raw["solver_conflicts"]
        groups = Evidence(geometry, raw["windows"], raw["repairs"]).groups("C0")
        assert groups == scope["trimmed_core"](geometry, raw["windows"], raw["repairs"], 4)
        edges = pairs(groups)
        assert edges <= pairs(raw["groups"])
        path = WORK / "outputs" / f"{label}-trim4.json"
        write(path, dict(nonsingleton_classes=[group for group in groups if len(group) > 1]))
        result[label] = dict(timing=timing, ties=pin(path), repair=pin(repair), seed=seed,
                             ciphertext_sha256=text_hash(ciphertext), pairs=len(edges),
                             pipeline=raw["status"])
    return result


if __name__ == "__main__":
    archived.blind(*sys.argv[1:])
