"""Paired, opened tie reruns on misses from the synthetic gate."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from unittest.mock import patch
import json
import shutil
import sys

from cr1413_common import definitions
from cr1558_rules import Evidence, pairs, score
from sc1409_replay_io import text_hash
from ug1560_decode import case_spec, evaluate, solve_batch, verify_seal
from ug1560_run import GEOMETRY, PAIRS
from ug1560_runtime import CAP, HARD, OUT, PYTHON, RESERVE, WORK, Job, awake, batch, checked, checkpoint, pin, read, start, verify, write
from ug1560_worker import local_case

REPAIR_LIMIT, REPAIR_CAP = 5000, 600
REPLAY = WORK / "replay"


def canonical(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build():
    for source in (Path("scripts/eg1279_priors.py"), Path("scripts/tk1310_common.py"), GEOMETRY):
        dest = REPLAY / source
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    native = REPLAY / "generated/tk1310"
    native.mkdir(parents=True, exist_ok=True)
    builds = {}
    for name in ("detect", "oracle"):
        dest = native / f"{name}.dylib"
        label = f"build-{name}"
        argv = ("clang++", "-O3", "-std=c++17", "-dynamiclib", f"scripts/tk1310_{name}.cpp", "-o", dest)
        builds[name] = dict(timing=checked([Job(label, 90, argv)])[label], binary=pin(dest))
    return builds


def blind(input_path, output, seed):
    # Run the 1558 deterministic-list function with its original constants.
    from pysat.solvers import Minisat22
    sys.path.insert(0, str((REPLAY / "scripts").resolve()))
    import tk1310_model
    conflicts = []

    class MeteredMinisat(Minisat22):
        def delete(self):
            if self.minisat:
                conflicts.append(self.accum_stats()["conflicts"])
            super().delete()

    scope = dict(WORK=WORK, REPAIR_LIMIT=REPAIR_LIMIT, sys=sys, patch=patch,
                 read=read, write=write, canonical=canonical)
    definitions(Path("scripts/cr1558_fresh.py"), {"blind_child"}, scope)
    with patch.object(tk1310_model, "Minisat22", MeteredMinisat):
        scope["blind_child"](input_path, output, seed)
    result = read(output)
    result["solver_conflicts"] = sum(conflicts)
    write(output, result)


def ties_for(label, index):
    spec = case_spec(label)
    case = local_case(verify(spec["packet"])["path"])
    raw_path = WORK / "outputs" / f"{label}-repair.json"
    cipher_path = WORK / "outputs" / f"{label}-cipher.json"
    write(cipher_path, case.ciphertext)
    name = f"{label}-repair"
    command = (PYTHON, "-B", Path(__file__), "blind", cipher_path, raw_path, 1560000+index)
    timing = batch([Job(name, REPAIR_CAP, command)])[name]
    if timing["watchdog"] or timing["returncode"]:
        return None, dict(status="INCOMPLETE", timing=timing,
                          reason=Path(timing["log"]["path"]).read_text()[-1600:])
    raw = read(raw_path)
    timing["solver_conflicts"] = raw["solver_conflicts"]
    geo = read(GEOMETRY)
    groups = Evidence(geo, raw["windows"], raw["repairs"]).groups("C0")
    scope = dict(defaultdict=defaultdict, combinations=combinations)
    definitions(Path("scripts/tt1554_run.py"), {"partition", "support", "trimmed_core"}, scope)
    assert groups == scope["trimmed_core"](geo, raw["windows"], raw["repairs"], 4)
    assert pairs(groups) <= pairs(raw["groups"])
    tie_path = WORK / "outputs" / f"{label}-trim4.json"
    write(tie_path, dict(nonsingleton_classes=[group for group in groups if len(group) > 1]))
    receipt = dict(status="SEALED", timing=timing, ties=pin(tie_path), repair=pin(raw_path),
                   ciphertext_sha256=text_hash(case.ciphertext), pipeline=raw["status"])
    write(OUT / f"{label.upper()}_FOLLOWUP_TIE_SEAL.json", receipt)
    key = read(verify(spec["answer_commitment"])["path"])
    return tie_path, dict(receipt, **score(groups, case.crib, key["plaintext"]))


def stage5():
    grade = read(OUT / "STAGE4.json")
    rows, builds = {}, {}
    checkpoint("STAGE5_START", status="RUNNING")
    for index, label in enumerate(label for pair in PAIRS for label in pair):
        if grade["plants"][label]["read"]:
            continue
        reserve = CAP+REPAIR_CAP+25+(180 if not builds else 0)
        if start()+HARD-RESERVE-awake() < reserve or shutil.disk_usage(WORK).free < 6*1024**3:
            rows[label] = dict(status="DROPPED", reason="Insufficient awake time or disk for the complete pair")
            continue
        if not builds:
            builds = build()
        ties, derivation = ties_for(label, index)
        if ties is None:
            rows[label] = derivation
            continue
        arms = {"tied": ties, "untied": None}
        configs = [(label, f"{label}-rerun-{arm}", path) for arm, path in arms.items()]
        solve_batch(configs)
        result = {arm: evaluate(verify_seal(f"{label}-rerun-{arm}"), case_spec(label)) for arm in arms}
        rows[label] = dict(status="COMPLETE", derivation=derivation, runs=result,
                           tie_specific_rescue=result["tied"]["read"] and not result["untied"]["read"])
        checkpoint(f"STAGE5_{label.upper()}", **rows[label])
    checkpoint("STAGE5", status="REPORT_ONLY" if rows else "NO_MISSES", rows=rows, builds=builds, gate_credit=0)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    assert action == "blind"
    blind(*args)
