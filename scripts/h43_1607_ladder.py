"""Freeze the Finnish practice packets, then run the conditional decode ladder."""

import argparse
from math import ceil
import subprocess

from ft1578_runtime import interruptible
from h43_1607_packets import RUNGS, build_packets, finnish_selection, historical_inputs
from h43_1607_run import OUT, WORK, before, checkpoint, run
from nj1606_common import OUT as PRIOR, ROOT, awake, pin, read, setup, verify
from nj1606_job import CAP_OUTCOMES
from nj1606_prepare import cuts_for, unit

PLANT_CAP = 3600
SHUFFLE_CAP = 1800
ANCHOR = "37-fi-960"


def same_frozen_decoder():
    frozen = read(OUT / "FROZEN_1606.json")
    for spec in frozen["sources"] + frozen["dependencies"]:
        verify(spec)


def finish_control():
    deadline = read(OUT / "STAGE0_START.json")["deadline_awake"]
    receipt = OUT / "RUN_29-en-960.json"
    control = read(receipt)
    assert control and control["outcome"] == "CERTIFIED" and control["grade"]["correct"] == 1027
    assert control["grade"]["hidden_correct"] == 67 and control["grade"]["messages"] == 9
    same_frozen_decoder()
    history, selection = historical_inputs(), finnish_selection()
    assert awake() < deadline
    checkpoint("STAGE0", status="PASS", control=pin(receipt), history=history,
               finnish_selection=selection)
    return read(OUT / "STAGE0.json")


def schedule():
    rows = []
    for rung in RUNGS:
        leaf = f"43-fi-{rung}"
        rows += [unit(leaf, "L1249", PLANT_CAP, "plant", collect=60),
                 unit(leaf + "-shuffle", "L1249", SHUFFLE_CAP, "null", needs=[leaf, "READ"])]
    return rows, unit(ANCHOR, "L1249", SHUFFLE_CAP, "plant", collect=60,
                      needs=["43-fi-960", "CAP"])


def git(*cmd, deadline):
    return subprocess.check_output(["git", *cmd], cwd=ROOT, text=True,
                                   timeout=max(1, deadline-awake())).strip()


def commit_packet_hashes(deadline):
    files = [OUT / f"{name}.json" for name in
             ("START", "STAGE0_START", "FROZEN_1606", "RUN_29-en-960", "STAGE0",
              "STAGE1_START", "PACKETS")]
    files += sorted((ROOT / "scripts").glob("h43_1607_*.py"))
    paths = [str(path.relative_to(ROOT)) for path in files]
    budget = ROOT / "scripts/check_artifact_budget.py"
    assert not git("diff", "--cached", "--name-only", deadline=deadline)
    git("add", "--", *paths, deadline=deadline)
    subprocess.run(["/Users/vycdev/eyeloop/venv/bin/python", "-B", str(budget)], cwd=ROOT,
                   check=True, timeout=max(1, deadline-awake()))
    git("commit", "-m", "Freeze step 1607 Finnish practice packets and shuffles", "--",
        *paths, deadline=deadline)
    commit = git("rev-parse", "HEAD", deadline=deadline)
    packet = OUT / "PACKETS.json"
    assert git("show", f"{commit}:{packet.relative_to(ROOT)}", deadline=deadline) == packet.read_text().strip()
    return commit


def prepare():
    try:
        control = finish_control()
    except Exception as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", error=repr(error))
        raise
    deadline = before(1, 1200)
    try:
        packets = build_packets(control, deadline)
        rows, anchor = schedule()
        checkpoint("PACKETS", status="FROZEN", **packets, schedule=rows, anchor=anchor,
                   decoder=pin(OUT / "FROZEN_1606.json"),
                   c1=control["finnish_selection"], read_min_correct=1007,
                   rules=dict(plant="At least 1007 correct letters and nine exact legal-key replays.",
                              shuffle="UNSAT or a cap with no legal ending is silent. Any legal ending is an alarm.",
                              cap="A cap ends the ladder, including a silent shuffle cap. "
                                  "A 960 plant cap permits the 37-card anchor.",
                              drop_order=["43-fi-800-shuffle", "43-fi-800", ANCHOR]))
        commit = commit_packet_hashes(deadline)
        keyed = {}
        for label, inputs in packets["inputs"].items():
            if "answer" not in inputs:
                continue
            result = run(unit(label, "L1249", 240, "keyed"), inputs, {}, deadline)
            keyed[label] = result["outcome"]
            assert result["outcome"] == "KEYED_SAT", f"{label}: {result['outcome']}"
        checkpoint("STAGE1", status="PASS", committed_packet_manifest=commit,
                   packet_manifest=pin(OUT / "PACKETS.json"), keyed=keyed)
    except Exception as error:
        checkpoint("STAGE1", status="UNSOUND", error=repr(error))
        raise


def selection_job(packets):
    # Step 1606 uses asset slots named for English. The unchanged scorer
    # takes the language and guard from the actual table filename.
    tables = packets["c1"]["assets"]
    job = read(PRIOR / "JOB.json")
    job["assets"] = {part + "_en.bin": tables[part + "_fi.bin"] for part in ("lm", "S")}
    return job


def run_ladder():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    same_frozen_decoder()
    deadline = before(2, 4 * 3600)
    packets = read(OUT / "PACKETS.json")
    selection = selection_job(packets)
    results, reads = {}, []
    stop = "All rungs completed"
    verdict = None
    for spec in packets["schedule"]:
        label = spec["id"]
        if "-800" in label and deadline-awake() < spec["cap"]:
            stop = f"Remaining awake time could not fit the full {label} cap"
            break
        try:
            result = run(spec, packets["inputs"][label], selection, deadline)
        except TimeoutError as error:
            stop = str(error)
            break
        results[label] = result
        outcome = result["outcome"]
        if outcome == "NULL-ALARM":
            verdict, stop = "NULL-ALARM", f"{label} produced a legal ending"
            break
        if outcome in {"UNSOUND", "SOLVER_ERROR"}:
            verdict, stop = "UNSOUND", f"{label} ended with {outcome}"
            break
        if outcome in CAP_OUTCOMES:
            stop = f"{label} ended with {outcome}"
            if label == "43-fi-960":
                try:
                    results[ANCHOR] = run(packets["anchor"], packets["inputs"][ANCHOR], selection, deadline)
                except TimeoutError as error:
                    stop += f". Anchor unavailable: {error}"
                if results.get(ANCHOR, {}).get("outcome") in {"UNSOUND", "SOLVER_ERROR"}:
                    verdict = "UNSOUND"
            break
        if spec["kind"] == "plant":
            if result.get("read"):
                reads.append(int(label.rsplit("-", 1)[1]))
            else:
                stop = f"{label} produced no qualifying read ({outcome})"
                break
        elif outcome != "UNSAT":
            verdict, stop = "UNSOUND", f"Unclassified shuffle outcome {outcome}"
            break
    if verdict is None:
        verdict = f"H43FI-READS-{min(reads)}" if reads else "H43FI-CAPS-960"
    outcomes = {label: row["outcome"] for label, row in results.items()}
    unrun = [spec["id"] for spec in packets["schedule"] if spec["id"] not in outcomes]
    checkpoint("STAGE2", status=verdict, reads=reads, outcomes=outcomes, stopped=stop,
               not_run=unrun, anchor_outcome=outcomes.get(ANCHOR))


def propose_addendum(ladder):
    packets = read(OUT / "PACKETS.json")
    lowest = min(ladder["reads"])
    next_down = {960: 899, 899: 800, 800: 718}[lowest]
    rows = []
    for rung in (lowest, next_down):
        cuts = packets["masks"][str(rung)] if str(rung) in packets["masks"] else cuts_for(rung)
        for kind, ending in (("plant", ""), ("shuffle", "-shuffle")):
            label = f"43-fi-{rung}{ending}"
            measured = read(OUT / f"RUN_{label}.json")
            basis = measured or read(OUT / f"RUN_43-fi-{lowest}{ending}.json")
            fallback = PLANT_CAP if kind == "plant" else SHUFFLE_CAP
            seconds = basis["timing"]["awake_seconds"] if basis else fallback
            row = dict(id=label, cards=43, law="L1249", language="fi", known_letters=rung,
                       cuts=cuts, kind=kind, cap_awake_seconds=ceil(seconds * 10),
                       cap_basis=dict(measured_here=bool(measured), awake_seconds=seconds,
                                      outcome=basis["outcome"] if basis else "unmeasured default"),
                       inputs=packets["inputs"].get(label),
                       collect_awake_seconds=60 if kind == "plant" else 0)
            if kind == "shuffle":
                row["needs"] = [label.removesuffix("-shuffle"), "READ"]
            rows.append(row)
    checkpoint("JOB_ADDENDUM", status="DRAFT_ONLY", observed_verdict=ladder["status"],
               step=1607, original_job=pin(PRIOR / "JOB.json"), lowest_read_rung=lowest,
               next_lower_rung=next_down, requires_new_direction=True, units=rows,
               assets=packets["c1"]["assets"],
               shuffle_rule=dict(seed=read(OUT / "STAGE0.json")["history"]["plants"]["43"]["shuffle_seed"],
                                 protected_positions=packets["protected"],
                                 constructor="nj1606_common.shuffle"),
               estimated_cap_note="Caps are ten times the measured awake time, rounded up. "
                                  "When a unit was unmeasured, use the lowest read rung's same-role "
                                  "measurement or the nominal step 1607 role budget.",
               job_request_submitted=False)


def handoff():
    before(3, 1200)
    ladder = read(OUT / "STAGE2.json")
    addendum = None
    if 960 in ladder["reads"]:
        propose_addendum(ladder)
        addendum = pin(OUT / "JOB_ADDENDUM.json")
    same_frozen_decoder()
    checkpoint("STAGE3", status="DONE", verdict=ladder["status"], addendum=addendum)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "ladder", "handoff"))
    args = parser.parse_args()
    setup(WORK / "tmp")
    interruptible()
    {"prepare": prepare, "ladder": run_ladder, "handoff": handoff}[args.action]()


if __name__ == "__main__":
    main()
