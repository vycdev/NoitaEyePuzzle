"""Propose exactly 16 touched cards and learn only verified native conflicts."""

import argparse
from collections import Counter
import ctypes
from itertools import chain
import json
from math import log, sqrt
import os
from random import Random
import shutil
from statistics import mean
import subprocess
import sys
import time
from unittest.mock import patch

import pysat
from pysat.card import CardEnc, EncType
from pysat.solvers import Minisat22

from cl1985_pilot import (FULL_CAP, SAMPLE_COUNT, SAMPLE_SEED, NativeDeck, deck,
                          full_assignment, mask, refuted, require_freeze, shrink)
from cl1985_run import (BINARY, DECKS, GIB, LAUNCHER, OUT, ROOT, SB, WORK, begin,
                        checkpoint, launch, native_check, practice, remaining)
from ft1578_runtime import awake, environment, pin, read, verify, write
from sb1982_pilot import grade_branch
from ss1981_score import rank_support
from su1981_run import COMPILE, case_paths

LIBRARY = WORK / "cl1985-native.dylib"
FREEZE = OUT / "SEARCH_FREEZE_R2.json"
LADDER = ((8, 600), (4, 600), (0, 1200))


class RungLimit(Exception):
    pass


class LocalNative:
    """Call the same native engine without starting a child for each probe."""

    def __init__(self, cpu_end, awake_end):
        self.check = ctypes.CDLL(str(LIBRARY)).cl1985_check
        self.check.argtypes = [ctypes.c_char_p] * 4 + [
            ctypes.c_double, ctypes.c_double, ctypes.c_uint64]
        self.check.restype = ctypes.c_int
        self.cpu_end = cpu_end
        self.awake_end = awake_end

    def __call__(self, binary, paths, cap, end, key_limit=1):
        assert binary == BINARY and end == self.awake_end
        cpu_left = self.cpu_end - time.process_time()
        if cpu_left <= 0 or awake() >= self.awake_end:
            raise RungLimit
        names = [os.fsencode(paths[field]) for field in ("wire", "keys", "receipt", "progress")]
        assert self.check(*names, min(cap, cpu_left), end, key_limit) == 0
        status = read(paths["receipt"])
        if status["status"] == "CAPPED" and (cap >= cpu_left or awake() >= self.awake_end):
            raise RungLimit
        return status


def preferences(bias, activity, rnd, iteration):
    scale = max(1, *(abs(score) for score in bias))
    # Prefer sites supported by the crib and by earlier sound rules.
    # The independent draws vary the ordering after the first proposal.
    jitter = 0.0 if iteration == 0 else 0.65 if iteration % 8 else 1.8
    rank = []
    for i, score in enumerate(bias, 1):
        count_in, count_out = activity[i], activity[-i]
        learned = (count_out - count_in) / sqrt(1 + count_in + count_out)
        noise = -log(-log(max(rnd.random(), 1e-15))) if jitter else 0
        rank.append((score / scale + 0.25 * learned + jitter * noise, i))
    return [i for _, i in sorted(rank, reverse=True)]


def propose(engine, order, supplied, width):
    # Extend the preferred in-cards only when a legal exact-width completion exists.
    if not engine.solve():
        return None
    chosen = sorted(supplied)
    for literal in order:
        if len(chosen) == width:
            break
        if literal not in supplied and engine.solve(assumptions=[*chosen, literal]):
            chosen.append(literal)
    assert len(chosen) == width
    return sorted(literal - 1 for literal in chosen)


def allowed_samples(n, width, supplied, cores):
    fixed = {x - 1 for x in supplied}
    free = sorted(set(range(n)) - fixed)
    rnd = Random(SAMPLE_SEED)
    # Keep the count conditional on the advertised supply. Also record the
    # fraction of all exact-width assignments represented by that supply.
    from math import comb

    supply_fraction = comb(len(free), width - len(fixed)) / comb(n, width)
    rule_masks = [(mask(x - 1 for x in core if x > 0),
                   mask(-x - 1 for x in core if x < 0)) for core in cores]
    allowed = 0
    fixed_mask = mask(fixed)
    for _ in range(SAMPLE_COUNT):
        sample = fixed_mask | mask(rnd.sample(free, width - len(fixed)))
        if not any(sample & inside == inside and not sample & outside
                   for inside, outside in rule_masks):
            allowed += 1
    return dict(allowed=allowed, draws=SAMPLE_COUNT, conditional_fraction=allowed / SAMPLE_COUNT,
                supply_fraction=supply_fraction,
                estimated_unconditional_fraction=allowed / SAMPLE_COUNT * supply_fraction)


def worker(packet_path, cap, deadline):
    start = time.process_time()
    folder = packet_path.parent
    packet = read(packet_path)
    n, width = packet["n"], packet["width"]
    supplied = {x + 1 for x in packet["support_in"]}
    assert not packet["support_out"] and packet["sites"][-1] == 0
    native = LocalNative(start + cap, deadline - 5)
    scrubbed = packet | {"support_in": []}
    oracle = NativeDeck(scrubbed, folder, native.awake_end)
    proof_paths = case_paths(folder / "proof")
    keys_path = folder / "witness.jsonl"
    cores_path = folder / "learned.jsonl"
    cards = list(range(1, n + 1))
    cnf = CardEnc.equals(lits=cards, bound=width, encoding=EncType.seqcounter).clauses
    cnf += [[x] for x in sorted(supplied)]
    rnd = Random(f"cl1985-v1/search/{folder.name}")
    bias = rank_support(scrubbed)["log_odds"]
    activity = Counter()
    proposals = full_caps = 0
    cores = []
    status = "CAPPED"
    witness = None

    def stats():
        return dict(cpu_seconds=round(time.process_time() - start, 6), proposals=proposals,
                    cores=len(cores), full_support_caps=full_caps,
                    mean_core_size=mean(map(len, cores)) if cores else None)

    with Minisat22(bootstrap_with=cnf) as engine, cores_path.open("w", buffering=1) as stream:
        with patch("cl1985_pilot.native_check", native):
            try:
                while time.process_time() < native.cpu_end and awake() < native.awake_end:
                    order = preferences(bias, activity, rnd, proposals)
                    support = propose(engine, order, supplied, width)
                    if support is None:
                        status = "CAPPED" if full_caps else "KEYLESS"
                        break
                    proposals += 1
                    literals = full_assignment(n, support)
                    result = oracle.check(literals, FULL_CAP)
                    if result["status"] == "KEY_LIMIT":
                        oracle.check_witness(oracle.scratch, support)
                        shutil.copy2(oracle.scratch["keys"], keys_path)
                        witness = pin(keys_path)
                        status = "WITNESS"
                        break
                    if refuted(result):
                        info = shrink(oracle, support, f"{folder.name}/{proposals}", proof_paths)
                        core = info["core"]
                        assert set(core) <= literals
                        cores.append(core)
                        activity.update(core)
                        engine.add_clause([-lit for lit in core])
                        info["proposal"] = proposals
                        info["support"] = support
                        # The verifier packet is reconstructible from its core and base packet.
                        info["verification_wire"].pop("path")
                        stream.write(json.dumps(info, sort_keys=True) + "\n")
                    else:
                        assert result["status"] == "CAPPED"
                        full_caps += 1
                        # Skip an unresolved proposal for scheduling only. This
                        # clause never enters the learned file or allowed sample.
                        engine.add_clause([-lit for lit in sorted(literals)])
                    if proposals % 8 == 0:
                        write(folder / "progress.json", stats())
            except RungLimit:
                pass
    counts = stats()
    sample = allowed_samples(n, width, supplied, cores)
    write(folder / "search.json", dict(
        **counts, status=status, cap_reason=("AWAKE" if awake() >= native.awake_end else "CPU")
        if status == "CAPPED" else "", sample=sample, k=next(
            sum(x is not None for x in row) for row in packet["crib"]),
        witness=witness, cores_file=pin(cores_path), packet=pin(packet_path)))


def disclosure(label, s):
    if not s:
        return []
    archive = read(SB / "PILOT_FREEZE.json")["cases"]
    inside = next(row["support_in"] for row in archive if row["tag"] == f"{label}-s{s}")
    case, answer = practice(label)
    origin = answer["sites"][-1]
    return sorted((x - origin) % case["n"] for x in inside)


def job(label, packet, supplied, cap, *, group="ladder"):
    path = WORK / group / label / "case.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, packet | {"support_in": supplied})
    return dict(tag=label, cap=cap, packet=pin(path))


def precheck(end):
    packet, reference, _, _ = deck("EN1")
    pilot = read(OUT / "STAGE1.json")["cohorts"]["EN1"]["cases"]
    native = LocalNative(time.process_time() + 20, end)
    direct = NativeDeck(packet, WORK / "native-precheck", end)
    comparisons = {}
    for tag, support in (("planted", reference), ("wrong", pilot[0]["support"])):
        full = full_assignment(83, support)
        paths = case_paths(direct.folder / f"{tag}-exec")
        old = direct.check(full, FULL_CAP, paths)
        fresh = case_paths(direct.folder / f"{tag}-library")
        with patch("cl1985_pilot.native_check", native):
            new = direct.check(full, FULL_CAP, fresh)
        for name in ("status", "mechanical_keys", "nodes"):
            assert old[name] == new[name], (tag, name)
        assert pin(paths["keys"])["sha256"] == pin(fresh["keys"])["sha256"]
        assert new["status"] == ("KEY_LIMIT" if tag == "planted" else "KEYLESS")
        comparisons[tag] = dict(status=new["status"], nodes=new["nodes"], witness=pin(fresh["keys"]))
    return comparisons


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert not FREEZE.exists()
    end = begin(2, 4500)
    launch([shutil.which(COMPILE[0]), *COMPILE[1:], "-dynamiclib",
            ROOT / "scripts/cl1985_native.cpp", "-o", LIBRARY], end, 120)
    expected = precheck(end)
    stages = []
    for s, cap in LADDER:
        jobs = []
        for label in DECKS:
            packet, support, _, _ = deck(label)
            supplied = disclosure(label, s)
            assert len(supplied) == s and set(supplied) <= set(support)
            jobs.append(job(f"{label}-s{s}", packet, supplied, cap))
        stages.append(dict(s=s, cases=jobs))
    write(FREEZE, dict(
        solver="cl1985-v1", native=pin(LIBRARY), runner=pin(__file__),
        wrapper=pin(ROOT / "scripts/cl1985_native.cpp"),
        pilot=pin(OUT / "PILOT_FREEZE.json"), pilot_result=pin(OUT / "STAGE1.json"),
        pysat=pysat.__version__, rung_sequence=stages, precheck=expected,
        rules="Minisat22 encodes membership and exactly 16 touched cards using a sequential "
              "counter. Full supports go to sb1982's unmodified glyph-path engine. The pushed "
              "pilot's shrink rule and fresh-state verification remain in use. Apply the "
              "negated verified core as a clause. No pilot cores, answers or path clauses enter "
              "the membership engine. Capped full supports are skipped for scheduling only.",
        proposer="For each proposal, greedily require in-cards in priority order whenever the "
                 "remaining membership clauses admit an exact-width completion. The priority "
                 "uses normalized step 1981 crib log odds, signed rule activity and seeded "
                 "Gumbel noise after the first proposal, stronger every eighth proposal.",
        grading="Seal each worker's first mechanical witness and independently re-encrypt "
                "all nine messages before and after one global crib-anchored renaming. A read "
                "requires 1027/1027. Each allowed-fraction sample is conditional on its supplied "
                "in-cards and uses only sound learned rules. Report the unconditional estimate too.",
        followups="An improvement reads at s=8 or s=4. Any s=0 read opens W4 and matched glyph "
                  "shuffles with support withheld and 1200 CPU seconds each, followed by K18 "
                  "on the reading deck and four fresh plants after a seed push.",
        workers=2, hard_memory_bytes=5 * GIB, stage_awake_seconds=4500))


def run_panel(panel, end):
    children = {}
    results = {}
    assert len(panel) <= 2
    try:
        for item in panel:
            if awake() >= end - 6:
                break
            tag, cap = item["tag"], item["cap"]
            path = ROOT / verify(item["packet"])["path"]
            with path.with_name("worker.log").open("w") as log:
                remaining(end)
                command = [LAUNCHER, str(5 * GIB), str(cap + 20), sys.executable, "-B",
                           __file__, "worker", path, str(cap), repr(end)]
                child = subprocess.Popen(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
            children[tag] = child, path
        while children and awake() < end:
            for tag, (child, path) in list(children.items()):
                if child.poll() is None:
                    continue
                result = read(path.with_name("search.json"))
                if child.returncode != 0 or result is None:
                    raise RuntimeError(f"{tag}: worker exit {child.returncode}, see {path.parent}")
                results[tag] = result
                del children[tag]
            if children:
                time.sleep(min(0.5, max(0, end - awake())))
    finally:
        for tag, (child, path) in children.items():
            if child.poll() is None:
                child.kill()
            child.wait()
            receipt = read(path.with_name("search.json"))
            progress = read(path.with_name("progress.json")) or {}
            results[tag] = receipt or dict(status="CAPPED", cap_reason="AWAKE", **progress)
    for item in panel:
        results.setdefault(item["tag"], dict(status="UNLAUNCHED", cap_reason="AWAKE"))
    return results


def grade_panel(results, truths):
    # Each worker's output hash is fixed before the controller consults the answers.
    for tag, result in results.items():
        result["read"] = False
        if result.get("witness") is None:
            continue
        case = ROOT / verify(result["packet"])["path"]
        keys = ROOT / verify(result["witness"])["path"]
        packet = read(case)
        # grade_branch also physically replays the renamed witness.
        status = case.parent / "sealed-witness-status.json"
        # The native status belongs to the witness call, which terminates the worker.
        shutil.copy2(case.parent / "probe/status.json", status)
        grade = grade_branch(dict(input=case, keys=keys, receipt=status), truths[tag])
        result.update(read=grade["read"], best=grade["best"],
                      mechanical_keys=grade["mechanical_keys"])


def run():
    end = begin(2, 4500)
    spec = read(FREEZE)
    commit = require_freeze(FREEZE, end)
    for name in ("native", "runner", "wrapper", "pilot", "pilot_result"):
        verify(spec[name])
    assert spec["pysat"] == pysat.__version__
    rungs = {}
    for panel in spec["rung_sequence"]:
        s = panel["s"]
        outcomes = run_panel(panel["cases"], end)
        truths = {tag: deck(tag.split("-")[0])[2] for tag in outcomes}
        grade_panel(outcomes, truths)
        rungs[str(s)] = outcomes
        checkpoint(f"RUNG_S{s}", status="COMPLETE", cases=outcomes, freeze_commit=commit)
    partial = [tag for s in ("8", "4") for tag, row in rungs[s].items() if row["read"]]
    withheld = [tag for tag, row in rungs["0"].items() if row["read"]]
    ran_out = any(row.get("cap_reason") == "AWAKE"
                  for row in chain.from_iterable(panel.values() for panel in rungs.values()))
    checkpoint("STAGE2", status="AWAKE_LIMIT" if ran_out else "COMPLETE",
               gate_reads=partial, withheld_reads=withheld, rungs=rungs, freeze_commit=commit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run", "worker"))
    parser.add_argument("packet", nargs="?")
    parser.add_argument("cap", nargs="?", type=int)
    parser.add_argument("deadline", nargs="?", type=float)
    args = parser.parse_args()
    environment(WORK / "cache")
    if args.action == "worker":
        from pathlib import Path

        worker(Path(args.packet), args.cap, args.deadline)
    else:
        (freeze if args.action == "freeze" else run)()


if __name__ == "__main__":
    main()
