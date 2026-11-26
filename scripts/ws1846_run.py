"""Control step 1846's two workers and independently grade completed keys."""

from collections import Counter
from itertools import combinations
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from time import sleep

from ft1578_runtime import Child, ROOT, awake, environment, pin, read, verify, write
from nj1606_common import grade
from lw1780_layout import check_packet, physical
from unittest.mock import patch

from ws1846_inputs import (CONTROL, FINNISH, MISSES, OUT, REPLAY, SHUFFLE, WORK,
                          begin, checkpoint, crib_info, load)
from ws1846_search import BUDGET_CPU, CPU_RESERVE, ROUNDS, distance

ASSETS = WORK / "assets"
PILOT = (*MISSES, FINNISH, SHUFFLE)
NULL_VERDICTS = {"UNSAT", "SCHEDULE_CAP", "CPU_CAP", "AWAKE_CAP", "MEMORY_CAP"}


def stage1_config(inputs):
    row = inputs[CONTROL]
    packet, truth = load(row["packet"]), load(row["answer"])
    packet["crib"] = truth["plaintext"]
    assert physical(packet, truth, frozen_law=False) == REPLAY
    path = WORK / "full-control.packet.json"
    write(path, packet)
    return row | dict(packet=pin(path), **crib_info(packet))


def solve(stage, specs, end):
    queue = iter(specs)
    active = {}
    decisions = {}
    for kind in ("solve", "logs"):
        (WORK / kind).mkdir(exist_ok=True)
    try:
        while len(decisions) < len(specs):
            if awake() < end - 5:
                while len(active) < 2 and (tag := next(queue, None)) is not None:
                    case = specs[tag]
                    label = f"s{stage}-{tag}"
                    output = WORK / "solve" / f"{label}.json"
                    log = WORK / "logs" / f"{label}.log"
                    config = WORK / "solve" / f"{label}.config.json"
                    request = {field: str(ROOT / verify(case[field])["path"])
                               for field in ("packet", "guess", "root") if field in case}
                    write(config, request | dict(assets=str(ASSETS)))
                    job = Child("ws1846_search.py", ("launch", config, output, end - 2, os.getpid()),
                                log, end - awake())
                    active[tag] = (job, output)
            if not active:
                break
            for tag, (job, output) in list(active.items()):
                timing = job.poll("stage_time" if awake() >= end else None)
                if timing is None:
                    continue
                assert timing["peak_sampled_threads"] <= 1
                del active[tag]
                raw = read(output) or {}
                rc = timing["returncode"]
                if timing["watchdog"] == "memory":
                    status = "MEMORY_CAP"
                elif timing["watchdog"] in {"stage_time", "time"}:
                    status = "AWAKE_CAP"
                elif rc in {-signal.SIGPROF, -signal.SIGXCPU}:
                    status = "CPU_CAP"
                elif rc == -signal.SIGKILL:
                    status = "KILLED_CAUSE_UNCONFIRMED"
                elif rc != 0:
                    status = "ERROR"
                else:
                    status = raw["status"]
                assert timing["cpu_seconds"] <= BUDGET_CPU, timing
                decisions[tag] = dict(status=status, timing=timing, log=pin(job.log),
                                      result={k: v for k, v in raw.items() if k != "key"},
                                      candidate=pin(output) if raw.get("key") else None)
                checkpoint(f"STAGE{stage}_CASE_{tag}", **decisions[tag])
            if active:
                sleep(.25)
    finally:
        for job, _ in active.values():
            job.poll("interrupted")
    for tag in specs.keys() - decisions.keys():
        decisions[tag] = dict(status="AWAKE_CAP_BEFORE_LAUNCH", candidate=None, timing=None)
    return decisions


def evaluate(decisions, specs):
    graded = {}
    for tag, row in decisions.items():
        if not row["candidate"]:
            graded[tag] = dict(qualifies=False, status=row["status"], verified_key=False)
            continue
        case = specs[tag]
        packet = load(case["packet"])
        key = load(row["candidate"])["key"]
        assert physical(packet, key, frozen_law=False) == REPLAY
        retained = OUT / f"KEY_{tag}.json"
        retained.write_text(json.dumps(key, separators=(",", ":")) + "\n")
        if "answer" not in case:
            graded[tag] = dict(qualifies=False, status="LEGAL_NULL_KEY",
                               verified_key=True, witness=pin(retained), **REPLAY)
            continue
        truth = load(case["answer"])

        def legal(row, letter, readers, law, n):
            return len(row) == n and sorted(row) == list(range(n)) and (
                sum(i != old for i, old in enumerate(row)) <= (4 if letter else 0))

        with patch.multiple("nj1606_common", check_packet=check_packet, legal=legal):
            certificate = grade(packet, truth, key, "W4")
        found = distance(key["T"], load(case["guess"])["T"])
        assert found == row["result"]["distance"]
        correct = certificate["correct"]
        graded[tag] = dict(**certificate, qualifies=correct >= 1007,
                           verified_key=True, distance_to_proposal=found,
                           witness=pin(retained),
                           status="QUALIFIED" if correct >= 1007 else "LEGAL_BELOW_98_PERCENT")
    return graded


def enforce_assets():
    current = read(OUT / "STAGE0.json")["assets"]
    prior = read(ROOT / "results/budgetw4_1829_20261126/STAGE0.json")["asset_pins"]
    selection = {k: current[k] for k in ("deadline.dylib", "sound-root.dylib")}
    for name in ("footprint-2400", "sh1723_footprint.dylib"):
        selection[name] = prior[name]
    return {name: verify(spec, ASSETS / name) for name, spec in selection.items()}


def stage1():
    from ws1846_checks import test

    end = begin(1, 3600)
    assets = enforce_assets()
    inputs = read(OUT / "STAGE0.json")["inputs"]
    tests = test(end)
    checkpoint("STAGE1_TOYS", **tests)
    specs = {CONTROL: stage1_config(inputs), SHUFFLE: inputs[SHUFFLE]}
    decisions = solve(1, specs, end)
    grades = evaluate(decisions, specs)
    passed = grades[CONTROL].get("correct") == 1027 and not grades[SHUFFLE]["verified_key"]
    passed &= grades[SHUFFLE]["status"] in NULL_VERDICTS
    checkpoint("STAGE1", status="PASSED" if passed else "STOP", decisions=decisions,
               grades=grades, input_full_control=specs[CONTROL]["packet"], assets=assets)
    return passed


def stage1_perturb():
    """Require the same full-text reader to correct a directed-entry error."""
    from ws1846_checks import forward
    from wr1784_rule import bans, row_legal

    end = begin(1, 3600)
    enforce_assets()
    original = read(OUT / "STAGE0.json")["inputs"][CONTROL]
    packet_path = WORK / "full-control.packet.json"
    packet = read(packet_path)
    guess = load(original["guess"])
    rows, reset = guess["T"], guess["q"]
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    before = [forward(body, reset, rows, sites) for body in packet["crib"]]
    supplied_bans = bans(packet["crib"], packet["ciphertext"], a)
    frequency = Counter(x for body in packet["crib"] for x in body)
    pinned = dict(packet["moves"])
    selected = None
    for letter in sorted(frequency, key=lambda x: (-frequency[x], x)):
        if not letter or letter in pinned:
            continue
        for i, j in combinations(range(n), 2):
            candidate = rows[letter].copy()
            candidate[i], candidate[j] = candidate[j], candidate[i]
            if not row_legal(candidate, letter, sites, n, supplied_bans[letter]):
                continue
            alternative = rows.copy()
            alternative[letter] = candidate
            encoded = [forward(body, reset, alternative, sites) for body in packet["crib"]]
            if encoded != before:
                selected = letter, i, j, alternative
                break
        if selected:
            break
    assert selected is not None
    letter, i, j, alternative = selected
    assert distance(rows, alternative) == 2
    proposal = WORK / "full-control-perturbed.guess.json"
    write(proposal, dict(q=reset, T=alternative))
    tag = CONTROL + "-perturbed"
    specs = {tag: original | dict(packet=pin(packet_path), guess=pin(proposal))}
    decisions = solve(1, specs, end)
    grades = evaluate(decisions, specs)
    passed = grades[tag].get("correct") == 1027 and grades[tag]["distance_to_proposal"] > 0
    checkpoint("STAGE1_PERTURB", status="PASSED" if passed else "STOP",
               perturbed_letter=letter, changed_destinations=[i, j],
               input=specs[tag], grades=grades, decisions=decisions)
    return passed


def freeze():
    stage1_receipt = read(OUT / "STAGE1.json")
    assert stage1_receipt["status"] == "PASSED"
    from importlib.metadata import version

    checkpoint("PROTOCOL", status="FROZEN", reader_commit=read(OUT / "STAGE0.json")["reader_commit"],
               source=[pin(ROOT / f"scripts/ws1846_{name}.py")
                       for name in ("inputs", "search", "run", "checks")],
               inputs={tag: {k: v for k, v in read(OUT / "STAGE0.json")["inputs"][tag].items()
                             if k in {"packet", "crib_sha256", "root", "guess"}}
                       for tag in PILOT},
               controls={name: pin(OUT / f"{name}.json") for name in
                         ("STAGE1", "STAGE1_TOYS_MULTIKEY", "STAGE1_PERTURB")},
               python_version=sys.version.split()[0], python_sat_version=version("python-sat"),
               assets=stage1_receipt["assets"], per_deck_cpu_seconds=BUDGET_CPU,
               launcher_cpu_seconds=BUDGET_CPU - CPU_RESERVE, two_workers=True,
               round_cpu_limits=[{"maximum_changed_entries": k, "slice_cpu_seconds": t}
                                 for k, t in ROUNDS],
               scope="Incremental nested balls with packet row pins and a free reset. The 1,100 "
                     "CPU seconds of nominal slices exclude setup and check for timeout between "
                     "limited SAT calls. The pre-exec guard applies to the entire deck. "
                     "Unrestricted query last. Caps leave feasibility unresolved.",
               pass_rule="Two of three English misses and the Finnish control reach at least "
                         "1007/1027 with independently verified exact nine-message replay, "
                         "and the matched shuffle returns no legal key.",
               fresh_rule="Only a passing pilot opens an offline-source audit and fresh 2+2 "
                          "720-floor panel with a 3/4 sealed lift bar and matched silent shuffles.")


def stage2():
    end = begin(2, 3600)
    path = OUT / "PROTOCOL.json"
    relative = path.relative_to(ROOT)
    published = subprocess.check_output(["git", "show", f"origin/main:{relative}"], cwd=ROOT)
    assert published == path.read_bytes()
    protocol = read(path)
    assert protocol["status"] == "FROZEN"
    for spec in [*protocol["source"], *protocol["assets"].values()]:
        verify(spec)
    archived = read(OUT / "STAGE0.json")["inputs"]
    specs = {tag: archived[tag] for tag in PILOT}
    assert all(specs[tag][field] == protocol["inputs"][tag][field]
               for tag in PILOT for field in ("packet", "guess", "root", "crib_sha256"))
    decisions = solve(2, specs, end)
    checkpoint("STAGE2_DECISIONS", status="SEALED_LOCALLY_BEFORE_GRADING", cases=decisions)
    grades = evaluate(decisions, specs)
    for tag in (*MISSES, FINNISH):
        truth, proposal = (load(specs[tag][field]) for field in ("answer", "guess"))
        grades[tag]["planted_move_entry_distance"] = distance(truth["T"], proposal["T"])
    qualifying_english = sum(grades[tag]["qualifies"] for tag in MISSES)
    passed = (qualifying_english >= 2 and grades[FINNISH]["qualifies"]
              and grades[SHUFFLE]["status"] in NULL_VERDICTS)
    checkpoint("STAGE2", status="PASS" if passed else "NO_GO",
               qualifying_english=qualifying_english, grades=grades,
               decision_receipt=pin(OUT / "STAGE2_DECISIONS.json"))
    if not passed:
        checkpoint("STAGE3", status="NOT_OPENED", reason="The archived pilot missed its predeclared pass bar.")


if __name__ == "__main__":
    environment(WORK / "tmp")
    action = sys.argv[1]
    if action == "stage1":
        sys.exit(0 if stage1() else 1)
    if action == "stage1-perturb":
        sys.exit(0 if stage1_perturb() else 1)
    if action == "freeze":
        freeze()
    elif action == "stage2":
        stage2()
    else:
        raise ValueError(action)
