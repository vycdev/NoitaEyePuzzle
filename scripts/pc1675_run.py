"""Freeze, run and checkpoint one canonical 37-card practice case."""

import argparse
import os
from pathlib import Path
import shutil

import pysolvers

from ft1578_runtime import Child, awake, pin, read, verify, write
from nj1606_common import grade, setup
from pc1675_profile import ARCHIVE, LANE1, OUT, ROOT, TAGS, WORK, archived, checkpoint

FREEZE = ROOT / "results/split43_1665_20261123/FREEZE.json"
BRIDGE = WORK / "deadline.dylib"
STAGES = {
    "pilot-en-960": ("STAGE2", 2400),
    "fresh-en-960": ("STAGE3_PLANT", 2400),
    "fresh-en-960-shuffle": ("STAGE3_SHUFFLE", 1800),
    "fi0-960-shuffle": ("STAGE4", 1800),
}
CLOSEOUT = 300


def configure():
    setup(WORK / "tmp")
    (WORK / "inputs").mkdir(exist_ok=True)
    (WORK / "solver").mkdir(exist_ok=True)


def verify_protocol():
    archive = read(ARCHIVE / "PROTOCOL.json")
    verify(archive["prior_freeze"], FREEZE)
    prior = read(FREEZE)
    for spec in prior["scripts"]:
        verify(spec)
    verify(prior["native_sat"], pysolvers.__file__)
    search = LANE1 / "generated/sealed37_1668/solver/deadline.dylib"
    verify(prior["native_timer"], search)
    if not BRIDGE.exists():
        shutil.copyfile(search, BRIDGE)
    verify(prior["native_timer"], BRIDGE)


def local_input(tag, part):
    dest = WORK / "inputs" / f"{tag}.{part}.json"
    if tag in TAGS:
        origin = archived(tag, part)
        if not dest.exists():
            shutil.copyfile(origin, dest)
        verify(pin(origin), dest)
    return dest


def freeze():
    configure()
    verify_protocol()
    entries = sorted((ROOT / "scripts").glob("pc1675_*.py"))
    return checkpoint("FREEZE", status="FROZEN_BEFORE_PILOT",
                      freeze=pin(FREEZE), timer=pin(BRIDGE), native_sat=pin(Path(pysolvers.__file__)),
                      scripts=list(map(pin, entries)),
                      allowed_opened_cases=list(TAGS), budgets={tag: cap for tag, (_, cap) in STAGES.items()},
                      priority="Physical destination order; prefer baseline pull then ascending source at each site.",
                      split="Use 1665 policy and unmodified initial stock cubes. Add canonical clauses before search.",
                      success="First independently verified full legal replay for practice; grade hidden letters after the candidate is sealed.",
                      stage3_rule="Run a fresh synthetic English plant and matched shuffle only if the pilot meets the practice gate.",
                      stage4_rule="Optional opened Finnish shuffle after the English gates.",
                      scope="One worker; synthetic data only; zero actual-puzzle recovery-gate credit.")


def allowed_run(tag):
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    if tag != "pilot-en-960":
        assert read(OUT / "STAGE2.json")["gate_pass"]
    if tag == "fi0-960-shuffle":
        assert read(OUT / "STAGE3_SHUFFLE.json") is not None


def run(tag):
    configure()
    allowed_run(tag)
    protocol = read(OUT / "FREEZE.json")
    for spec in protocol["scripts"]:
        verify(spec)
    verify_protocol()
    label, cap = STAGES[tag]
    assert not (OUT / f"{label}.json").exists(), "Preserve prior decision"
    deadline = read(OUT / "START.json")["awake_clock"] + 14400
    if awake() + cap + CLOSEOUT >= deadline:
        return checkpoint(label, status="SKIPPED_TIME", gate_pass=False,
                          required_worker_awake_seconds=cap, closeout_reserve_seconds=CLOSEOUT)
    packet, root = (local_input(tag, kind) for kind in ("packet", "root"))
    snapshot = WORK / "solver" / f"{tag}.snapshot.json"
    log = WORK / "solver" / f"{tag}.log"
    checkpoint(f"{label}_START", status="RUNNING", cap_awake_s=cap,
               packet=pin(packet), root=pin(root), freeze=pin(OUT / "FREEZE.json"))
    child = Child("pc1675_worker.py",
                  lambda start: (packet, root, FREEZE, BRIDGE, snapshot, start, cap, os.getpid(), 960),
                  log, cap)
    try:
        from time import sleep
        while child.poll("threads" if child.peak_threads > 1 else None) is None:
            sleep(0.4)
    finally:
        if child.result is None:
            child.poll("interrupted")
    timing = child.result
    current = read(snapshot) or {}
    status = current.get("status", "ERROR")
    if timing["watchdog"] == "time" and status in {"ERROR", "RUNNING", "TIME_CAP"}:
        status = "TIME_CAP"
    elif timing["watchdog"] or timing["returncode"] or status == "RUNNING":
        status = "ERROR"
    if not current:
        return checkpoint(label, status=status, gate_pass=False, timing=timing, log=pin(log))
    fields = ("elapsed", "initial_root_closed", "partition_finished_s", "build_seconds",
              "root_total", "root_closed", "root_open", "root_solved", "leaf_closed", "leaf_open",
              "leaf_solved", "prefix_models", "unreadable_prefix_models", "sat", "lazy", "history",
              "stock_cnf", "canonical_cnf", "canonical_rows", "root_plan", "first_prefix_class_s")
    counters = {k: current[k] for k in fields}
    fields = dict(status=status, solver_status=current["status"], timing=timing,
                  counters=counters, snapshot=pin(snapshot), log=pin(log),
                  packet=pin(packet), root=pin(root))
    checkpoint(f"{label}_DECISION", **fields)
    result = None
    if status == "REPLAY":
        witness = current["certificate"]["witness"]
        witness_path = WORK / "solver" / f"{tag}.witness.json"
        write(witness_path, witness)
        fields.update(witness=pin(witness_path), witness_seconds=current["certificate"]["seconds"])
        if not tag.endswith("-shuffle"):
            answer = archived(tag, "answer") if tag in TAGS else WORK / "evaluator/fresh-en.answer.json"
            result = grade(read(packet), read(answer), witness, "L1249")
            compact = ("correct", "total", "hidden", "hidden_correct", "messages", "ciphertext_equivalent",
                       "residuals", "text_sha256", "legal_distinct_key")
            result = {key: result[key] for key in compact}
    return checkpoint(label, gate_pass=status == "REPLAY" and result is not None, grade=result, **fields)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", *STAGES))
    action = parser.parse_args().action
    (freeze if action == "freeze" else lambda: run(action))()
