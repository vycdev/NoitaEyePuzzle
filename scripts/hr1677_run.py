"""Check row partition exactness, freeze the rule and run the gated practice cases."""

import argparse
import os

from ft1578_runtime import Child, ROOT, awake, pin, read, verify, write
from hr1677_common import BRIDGE, FREEZE, OUT, PILOT, WORK, begin, checkpoint, paths
from nj1606_common import grade, setup

BASELINE = WORK / "solver/baseline.snapshot.json"
RESUME = WORK / "solver/pilot-resume.json"
RULE = OUT / "RULE.json"


def stage2():
    previous = read(OUT / "STAGE2.json") or {}
    attempt = previous.get("attempt", 0) + 1
    assert attempt <= 2 and (attempt == 1 or previous["status"] == "SOUNDNESS_FAILED")
    if attempt > 1:
        write(OUT / "STAGE2_FIRST_ATTEMPT.json", previous)
    end = begin(2, 1150)
    output = WORK / "solver" / f"soundness-{attempt}.json"
    log = output.with_suffix(".log")
    timing = Child("hr1677_soundness.py", (output, end-2), log,
                   end-awake()).wait()
    soundness = read(output) or {}
    if timing["returncode"] or timing["watchdog"] or soundness.get("status") != "PASS":
        checkpoint("STAGE2", status="SOUNDNESS_FAILED", attempt=attempt, timing=timing, log=pin(log))
        return False
    sealed = read(BASELINE)
    fields = ("status", "formula_sha256", "root_closed", "pieces", "open_frontier", "plans",
              "proofs", "prefix_models")
    write(RESUME, {name: sealed[name] for name in fields})
    historical = read(WORK / "solver/1668-pilot.snapshot.json")
    wanted = {tuple(row["path"]) for row in historical["open_frontier"]}
    profiles = {}
    # The oracle stage's activity samples are comparison receipts only. Repeat
    # the probes from Stage 0's sanitized cubes so no Stage 1 data sets the rule.
    from hr1677_stage1 import launch

    for piece in read(RESUME)["open_frontier"]:
        if tuple(piece["path"]) not in wanted:
            continue
        slot = "-".join(map(str, piece["path"]))
        cube = WORK / "solver" / f"rule-piece-{slot}.json"
        write(cube, {k: piece[k] for k in ("path", "literals")} |
              {"formula_sha256": sealed["formula_sha256"]})
        cap = min(370, end-awake()-5)
        assert cap > 300
        row = launch(f"rule-activity-{slot}", cube, cap, "--probe-seconds", 300)
        assert row["status"] in {"TIME_CAP", "EXHAUSTED", "REPLAY", "MEMORY_CAP"}
        assert not row["oracle_only"] and row["rank"]
        profiles[slot.replace("-", ":")] = row
        checkpoint("STAGE2_ACTIVITY", status="ANSWER_FREE", probes=profiles)
    assert len(profiles) == 2
    ranks = {slot: row["rank"] for slot, row in profiles.items()}
    scripts = sorted((ROOT / "scripts").glob("hr1677_*"))
    rule = dict(status="FROZEN", law="L1249", split_1665=pin(FREEZE),
                input_960=pin(paths(PILOT)[0]), pilot_formula_sha256=sealed["formula_sha256"],
                pilot_resume_input=pin(RESUME),
                bridge=pin(BRIDGE), scripts=list(map(pin, scripts)), pilot_ranks=ranks,
                pilot_profile_receipts={p: row["snapshot"] for p, row in profiles.items()},
                move_variables="Stock move arc variables and the two nonidentity shape selectors only",
                score="Count every occurrence in native learned clauses of row variables unforced at the start of the cube. Descending count, descending supplied frequency, ascending row index.",
                selected_rows="One row per target cube, first in rank with two or more propagation-consistent arms",
                arms="Identity, or triangle/swaps crossed with the first physical destination with a nonstationary pull",
                arm_order="Descending implication count, then shape width and site; FIFO existing terminal conflict ladder",
                activity_seconds=300, target_pieces=2, fresh_stock_awake_s=300,
                fresh_target_order="Most stock visits, then deepest path, then lexicographic path",
                fresh_profile_state="Profile each of at most two frozen-policy stall candidates in the same solver. Stop on replay or closure. Use its ranked rows only if still open.",
                pilot_resume="Rebuild the identical stock formula and resume the reproduced closures. Re-split only the two historical open cubes using fresh answer-free 300s probes from Stage 2. Any additional open cubes stay on the stock schedule.",
                max_case_awake_seconds=2400, optional_shuffle_awake_seconds=1800,
                pilot_budget="Charge both rule activity workers and the final solver to the 2400s case cap.",
                success="First legal key re-encrypting all nine messages and independently grade all 67 hidden letters",
                blocking="Exactly block a projected prefix key only if its deterministic full replay fails",
                fresh_seed_base=1677000000, fresh_source="PG:21583")
    write(RULE, rule)
    oracle = read(OUT / "STAGE1.json")["oracle_minima"]
    first_choices = {p: r[0] for p, r in ranks.items()}
    overlap = {path: {order: {kind: [row] if row in minima[kind]["rows"] else []
                             for kind in ("used", "raw")} for order, minima in oracle.items()}
               for path, row in first_choices.items()}
    checkpoint("STAGE2", status="PASS_FROZEN", attempt=attempt, timing=timing, soundness=soundness, rule=pin(RULE),
               initial_activity_first_choice=first_choices, provisional_overlap=overlap)
    return True


def gate(tag, cap, end, resume=None):
    packet, root, _ = paths(tag)
    cap = min(cap, end-awake()-1)
    if cap <= 0:
        raise TimeoutError("Gate budget expired")
    target = WORK / "solver" / f"{tag}.snapshot.json"
    args = ("--resume", resume) if resume else ()
    timing = Child("hr1677_gate.py", lambda start: (
        packet, root, RULE, target, start, cap, os.getpid(), *args), target.with_suffix(".log"), cap).wait()
    row = read(target) or {}
    if timing["watchdog"] == "memory" or row.get("status") == "MEMORY_CAP":
        status = "MEMORY_CAP"
    elif timing["watchdog"] == "time":
        status = "TIME_CAP"
    elif timing["returncode"] or not row:
        status = "ERROR"
    else:
        status = row["status"]
    fields = ("formula_sha256", "cnf", "elapsed", "sat", "initial_root_closed", "root_total", "root_closed",
              "root_open", "root_solved", "leaf_closed", "leaf_open", "leaf_solved", "ranked_splits",
              "target_subtrees", "history", "prefix_models", "unreadable_prefix_models")
    return dict(tag=tag, status=status, timing=timing, snapshot=pin(target) if row else None,
                log=pin(target.with_suffix(".log")), packet=pin(packet), root=pin(root),
                **{name: row[name] for name in fields if name in row})


def grade_replay(decision):
    if decision["status"] != "REPLAY":
        return None
    tag = decision["tag"]
    packet, _, truth = paths(tag)
    payload = read(ROOT / verify(decision["snapshot"])["path"])
    answer = payload["certificate"]["witness"]
    status = grade(read(packet), read(truth), answer, "L1249")
    assert status["messages"] == 9 and status["hidden"] == 67 and status["ciphertext_equivalent"]
    return status | dict(path=payload["certificate"]["path"], witness_seconds=payload["certificate"]["seconds"])


def comparison():
    old = read(WORK / "solver/1668-pilot.snapshot.json")
    initial_live = WORK / "solver/1674-pilot.snapshot.json"
    live = WORK / "solver/1674-pilot-latest.snapshot.json"
    from shutil import copyfile
    from hr1677_common import ARCHIVE, LANE1
    previous = LANE1 / "generated/suffixnogood37_1674/solver" / f"{PILOT}.snapshot.json"
    if previous.exists():
        copyfile(previous, live)
    records = {"1668": old, "1674_early": read(initial_live), "1674_latest": read(live)}
    result = {}
    old_decision = read(ARCHIVE / "STAGE1_DECISIONS.json")["decisions"][PILOT]
    for label, snap in records.items():
        if not snap:
            continue
        result[label] = {k: snap[k] for k in ("status", "elapsed", "initial_root_closed",
                                             "partition_finished_s", "root_total", "root_closed", "root_open",
                                             "leaf_open", "sat", "prefix_models", "open_frontier")}
    assert old_decision["counters"]["sat"] == result["1668"]["sat"]
    result["1668"]["cpu_seconds"] = old_decision["timing"]["cpu_seconds"]
    final = read(LANE1 / "results/suffixnogood37_1674_20261123/STAGE2B_DECISIONS.json")
    if final and "1674_latest" in result:
        decision = final.get("decisions", {}).get(PILOT, {})
        if decision.get("timing"):
            result["1674_latest"]["cpu_seconds"] = decision["timing"].get("cpu_seconds")
    if "1674_latest" in result:
        result["1674_latest"]["snapshot"] = pin(live)
    return result


def stage3():
    end = begin(3, 2430)
    verify(read(RULE)["pilot_resume_input"], RESUME)
    probe_timings = [p["timing"] for p in read(OUT / "STAGE2_ACTIVITY.json")["probes"].values()]
    probe_awake = sum(p["awake_seconds"] for p in probe_timings)
    probe_cpu = sum(p["cpu_seconds"] for p in probe_timings)
    decision = gate(PILOT, 2400 - probe_awake, end, resume=RESUME)
    charged = dict(awake_seconds=probe_awake + decision["timing"]["awake_seconds"],
                   cpu_seconds=probe_cpu + decision["timing"]["cpu_seconds"],
                   probe_awake_seconds=probe_awake, probe_cpu_seconds=probe_cpu)
    checkpoint("STAGE3_DECISION", status=decision["status"], decision=decision, rule=pin(RULE))
    grader = grade_replay(decision)
    oracle = read(OUT / "STAGE1.json")["oracle_minima"]
    overlap = {}
    for row in decision.get("ranked_splits", []):
        letter = row["row"]
        overlap[":".join(map(str, row["path"]))] = {
            order: {kind: [letter] if letter in m[kind]["rows"] else [] for kind in ("used", "raw")}
            for order, m in oracle.items()}
    checkpoint("STAGE3", status="PASS" if grader else decision["status"], decision=decision,
               grade=grader, overlap=overlap, historical=comparison(), charged_pilot=charged)
    return grader is not None


def stage4():
    from hr1677_fresh import build

    end = begin(4, 4600)
    plant = build(min(end, awake()+300))
    checkpoint("STAGE4_INPUTS", status="ROUND_TRIPPED", **plant)
    decision = gate("fresh-en-960", 2400, end)
    checkpoint("STAGE4_DECISION", status=decision["status"], decision=decision)
    grader = grade_replay(decision)
    null = None
    if end-awake() >= 1810:
        null = gate("fresh-en-960-shuffle", 1800, end)
    checkpoint("STAGE4", status="PASS" if grader else decision["status"], decision=decision, grade=grader,
               shuffle=null, inputs=pin(OUT / "STAGE4_INPUTS.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("2", "3", "4"))
    args = parser.parse_args()
    setup(WORK / "tmp")
    if RULE.exists() and args.stage != "2":
        frozen = read(RULE)
        for item in [frozen["bridge"], frozen["split_1665"], *frozen["scripts"]]:
            verify(item)
    if args.stage == "2":
        stage2()
    elif args.stage == "3":
        assert read(OUT / "STAGE2.json")["status"] == "PASS_FROZEN"
        if not stage3():
            checkpoint("STAGE4", status="SKIPPED_PILOT_GATE")
    else:
        assert read(OUT / "STAGE3.json")["status"] == "PASS"
        stage4()
