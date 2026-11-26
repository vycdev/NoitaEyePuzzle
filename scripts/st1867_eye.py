"""One gated feasibility census for the Noita Eye puzzle."""
from hashlib import sha256
import json
import os
import sys
from time import process_time

from st1867_run import (K, N, NAMES, OUT, ROOT, SHORT_NAMES, WORK, clock, cpu,
                        framing, opening_tree, physical, prefix_lengths, pulls,
                        pushed, record, rt, stage)
from st1867_sat import Tracker

EYE_PATH = "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"


def freeze():
    clock()
    power = rt.read(OUT / "STAGE2.json")
    assert power["status"] == "COMPLETE" and power["power_pass"]
    passed = {}
    for depth, rules in sorted(power["powered_by_depth"].items(), key=lambda entry: int(entry[0])):
        for rule in rules:
            passed.setdefault(rule, int(depth))
    prior = (rt.read(OUT / "STAGE0.json")["cpu_seconds"] +
             rt.read(OUT / "STAGE1.json")["cpu_seconds"] + power["total_cpu_seconds"])
    per = int(min(285, (12000 - prior - 90) / (2 * len(passed)),
                  (12350 - clock()) / (4 * len(passed))))
    assert per >= 1
    record("EYE_FREEZE", status="FROZEN_BEFORE_EYE", eye_reads=0,
           source=EYE_PATH, expected_sha256=EYE_SHA, remove_first_glyph=True,
           order=NAMES, prior_cpu_seconds=prior,
           prefix_cpu_cap=per, continuation_cpu_cap=per, selected=passed,
           interpretation="A capped arm is unresolved. Prefix SAT is admitted only at that depth. "
                          "Any prefix model is sealed without interpreting it. "
                          "Only a whole-tree SAT witness receives an automatic ciphertext replay.",
           core_rule="On UNSAT, unroll independent message paths from the common reset and "
                     "use guarded glyph observations to check deletion-minimal positions "
                     "within the remaining prefix CPU cap. Report any unfinished checks.",
           pins=[rt.pin(OUT / "STAGE2.json"), rt.pin(ROOT / "scripts/st1867_eye.py"),
                 rt.pin(ROOT / "scripts/st1867_sat.py"), rt.pin(ROOT / "scripts/st1867_run.py")])


def cut_bodies(cipher, depth):
    lengths = [0] * len(cipher)
    for read in opening_tree(cipher)[:depth]:
        for b, t in read.positions:
            lengths[b] = t + 1
    return [body[:length] for body, length in zip(cipher, lengths, strict=True)]


def core(cipher, tables, stop):
    """Find a deletion-minimal set without presupposing the observed trie."""
    if process_time() >= stop:
        return dict(status="MINIMIZATION_CAP", positions_checked=0)
    tracker = Tracker(cipher, tables, N, K, sum(map(len, cipher)), guards=True, merge=False)
    try:
        tracker.extend(len(tracker.nodes))
        active = list(tracker.observations)
        indices = {lit: i for i, lit in enumerate(active)}
        verdict, _ = tracker.solve(stop, active)
        assert verdict is not True, "Exact prefix could not be replayed"
        if verdict is None:
            return dict(status="MINIMIZATION_CAP", positions_checked=0)
        active = sorted(tracker.solver.get_core(), key=indices.get)
        necessary, inconclusive = set(), set()
        for lit in active[:]:
            if lit not in active:
                continue
            trial = [j for j in active if j != lit]
            verdict, _ = tracker.solve(stop, trial)
            if verdict is False:
                active = sorted(tracker.solver.get_core(), key=indices.get)
            elif verdict is True:
                necessary.add(lit)
            else:
                inconclusive.add(lit)
        assert set(active) <= necessary | inconclusive
        positions = [tracker.nodes[indices[lit]].positions[0] for lit in active]
        return dict(status="MINIMIZATION_CAP" if set(active) & inconclusive else "DELETION_MINIMAL",
                    positions=[[SHORT_NAMES[b], t + 1] for b, t in positions],
                    positions_checked=len(set(active) & necessary))
    finally:
        tracker.close()


def seal(rule, kind, model):
    path = WORK / f"st1867_{rule}_{kind}.sealed"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as stream:
        json.dump(model, stream, separators=(",", ":"))
    path.chmod(0)
    return path.name


def evaluate(cipher, rule, depth, prefix_cap, whole_cap):
    began = process_time()
    tables = pulls(rule)
    tracker = Tracker(cipher, tables, N, K, 1027)
    try:
        tracker.extend(depth)
        value, calls = tracker.solve(began + prefix_cap)
        row = dict(depth=depth, verdict={True: "SAT", False: "UNSAT", None: "CAP"}[value],
                   prefix_seconds=process_time() - began, prefix_calls=calls)
        if value is False:
            row["core"] = core(cut_bodies(cipher, depth), tables, began + prefix_cap)
        elif value:
            row["prefix_seal"] = seal(rule, "prefix_model", tracker.solver.get_model())
            whole_start = process_time()
            tracker.extend(len(tracker.nodes))
            value, calls = tracker.solve(whole_start + whole_cap)
            row["whole_verdict"] = {True: "SAT", False: "UNSAT", None: "CAP"}[value]
            row["whole_calls"] = calls
            if value:
                sites, reset, readers = tracker.witness()
                row["replayed_characters"] = physical(cipher, sites, reset, readers, tables, N, K)
                assert row["replayed_characters"] == 1027
                row["whole_seal"] = seal(rule, "whole_key", dict(sites=sites, reset=reset, bank=readers))
            elif value is False:
                row["whole_core"] = core(cipher, tables, whole_start + whole_cap)
            row["whole_seconds"] = process_time() - whole_start
        return {**row, "cpu_seconds": process_time() - began}
    finally:
        tracker.close()


def census():
    stage("STAGE3")
    revision = pushed("EYE_FREEZE.json")
    protocol = rt.read(OUT / "EYE_FREEZE.json")
    for pin in protocol["pins"]:
        rt.verify(pin)
    assert rt.read(OUT / "STAGE2.json")["power_pass"]
    began = cpu()
    with (WORK / "st1867_eye_started").open("x") as guard:
        guard.write(revision + "\n")
    raw = (ROOT / protocol["source"]).read_bytes()
    assert sha256(raw).hexdigest() == protocol["expected_sha256"]
    messages = json.loads(raw)["messages"]
    cipher = [messages[name]["values"][1:] for name in protocol["order"]]
    assert list(map(len, cipher)) == framing()["lengths"]
    assert prefix_lengths(cipher) == list(map(tuple, framing()["opening_pairs"]))
    rows = {}
    for rule, depth in protocol["selected"].items():
        clock()
        result = evaluate(cipher, rule, depth, protocol["prefix_cpu_cap"],
                          protocol["continuation_cpu_cap"])
        rows[rule] = result
        record("EYE_CHECKPOINT", status="IN_PROGRESS", eye_reads=1, rows=rows,
               freeze_revision=revision, cpu_seconds=cpu() - began)
        if result.get("whole_verdict") == "SAT":
            break
    record("STAGE3", status="CANDIDATE" if any(r.get("whole_verdict") == "SAT"
                                               for r in rows.values()) else "COMPLETE",
           eye_reads=1, rows=rows, freeze_revision=revision, cpu_seconds=cpu() - began,
           readable=False)


if __name__ == "__main__":
    {"freeze": freeze, "census": census}[sys.argv[1]]()
