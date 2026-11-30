"""Call the frozen P37 reader and LRAT proof engine on step 2121 packets."""

from argparse import ArgumentParser
from contextlib import contextmanager
from copy import deepcopy
import sys
from unittest.mock import patch

from bc2121_protocol import (
    GEN, LABELS, LANE1, OUT, READER_BUILD, ROOT, SIZES, awake, check, checkpoint, deadline,
    import_lane2, pin, read, verify, write,
)

import_lane2()
import ft1578_runtime as runtime
import sf2097_search as reader
import wp2110_engine as prover
import wp2110_pipeline as pipeline
from cd2089_banks import digest
from cp2106_engine import cpu, verify_key
from dr2012_model import LENGTHS, MIN_CORRECT, make_key, replay
from jl1966_cases import pattern


@contextmanager
def local_runtime():
    # The source and compiled readers remain in their original lanes. Redirect
    # only path resolution and pins for outputs made in this workspace.
    with patch.multiple(runtime, ROOT=ROOT), patch.multiple(reader, ROOT=ROOT), patch.multiple(
            pipeline, ROOT=ROOT):
        runtime.environment(GEN / "tmp")
        runtime.interruptible()
        yield


def case_receipt(arm, label):
    return OUT / f"{arm}_{label}.json"


def remove_proof_logs(directory):
    if directory.exists():
        for width in SIZES:
            for name in ("search.log", "check.log"):
                (directory / str(width) / name).unlink(missing_ok=True)
            for name in ("formula.cnf", "refutation.lrat"):
                assert not (directory / str(width) / name).exists()


def run_full(arm, label, packet, frozen, end):
    directory = GEN / "runs" / arm / label
    plan = {name: deepcopy(frozen[name]) for name in ("reader", "proof")}
    if arm == "shared":
        plan["proof"]["sizes"] = []
    original_read = pipeline.run_case

    def reader_only_if_key(*args, **kwargs):
        result = original_read(*args, **kwargs)
        if result["key"]:
            plan["proof"]["sizes"] = []
        return result

    def checked_proof(case, target, cap, limit):
        return prover.solve(case, target, cap, limit, keep=False)

    result_path = directory / "result.json"
    if result_path.exists():
        # The frozen engine completed and sealed this result before a receipt
        # writer error. Finish the outer receipt without running a search twice.
        result = read(result_path)
        measured = result["reader"]["cpu_s"] + result["total_proof_cpu_s"]
        timing = "sealed engine CPU, excluding controller overhead"
    else:
        started = cpu()
        with patch.multiple(pipeline, run_case=reader_only_if_key, solve=checked_proof):
            result = pipeline.solve_packet(directory, packet, plan, end, READER_BUILD)
        measured = cpu() - started
        timing = "worker and controller CPU"
    seal = pin(result_path)
    remove_proof_logs(directory / "proof")
    journal = result["reader"].get("journal")
    if journal is None:
        journal_path = directory / "reader/screen"
        screens = [read(journal_path / str(w) / "receipt.json") for w in SIZES
                   if (journal_path / str(w) / "receipt.json").exists()]
        statuses = {str(r["width"]): r["status"] for r in screens}
        reader_cpu_by_size = {str(r["width"]): r["cpu_s"] for r in screens}
    else:
        state = read(ROOT / journal["path"])
        statuses = {str(r["width"]): r["status"] for r in state["identity"]["screen"]}
        statuses.update({str(r["m"]): r["status"] for r in state["events"]})
        reader_cpu_by_size = result["reader"]["spent_by_size"]
    durations = dict(reader_cpu_s=result["reader"]["cpu_s"],
                     proof_phase_cpu_s=result["total_proof_cpu_s"], measured_cpu_s=measured,
                     timing_basis=timing)
    checkpoint(case_receipt(arm, label).stem, status="SEALED", label=label, arm=arm,
               packet=packet, frozen_result=seal, reader_sizes=statuses,
               reader_cpu_by_size=reader_cpu_by_size, **durations)


def compare(key, found, truth, crib):
    # Use the same single global name assignment as P37. Names observed in
    # the crib are fixed. The reference text names only unused crib classes.
    space = len(key["sites"]) - 1
    lengths = list(map(len, crib))
    assert pattern([row[:length] for row, length in zip(found, lengths, strict=True)], space)[0] == crib
    assert pattern([row[:length] for row, length in zip(truth, lengths, strict=True)], space)[0] == crib
    omitted = {(i, j) for i, length in enumerate(lengths) for j in range(length, 30)}
    names = reader.anchoring(found, truth, omitted)
    named = [[names[a] for a in line] for line in found]
    sites = key["sites"][:]
    for token, name in names.items():
        sites[name] = key["sites"][token]
    correct = sum(a == b for x, y in zip(named, truth, strict=True)
                  for a, b in zip(x, y, strict=True))
    return dict(key, sites=sites), named, correct


def grade_full(arm, label, stage0):
    record = read(case_receipt(arm, label))
    for spec in (record["frozen_result"], record["packet"], stage0["truth"]):
        verify(spec)
    result = read(ROOT / record["frozen_result"]["path"])
    packet = read(ROOT / record["packet"]["path"])
    truth = read(ROOT / stage0["truth"]["path"])["plaintext"]
    proofs = result["proofs"]
    proved = [w for w in SIZES if proofs.get(str(w), {}).get("status") == "KEYLESS"]
    for width in proved:
        row = proofs[str(width)]
        assert not row["retained_trace"] and row["rounds"][-1]["solver_verdict"] == "UNSAT"
        assert set(row["certificate"]) == {"cnf", "lrat", "checker_log"}
    width, correct, source, chosen = None, None, None, None
    if selected := result["reader"]["key"]:
        width, source = selected["key_size"], "reader"
        chosen = verify(selected["witness"])
        key, found = reader.witnessed(ROOT / chosen["path"], packet, width)
    elif selected := next((proofs[str(w)] for w in SIZES
                           if proofs.get(str(w), {}).get("status") == "WITNESS"), None):
        width, source = selected["width"], "proof"
        chosen = verify(selected["witness"])
        witness = read(ROOT / chosen["path"])
        assert verify_key(dict(packet, width=width), witness)
        key = make_key(witness["q"], 1, witness["sites"], witness["separator_row"])
        found = witness["plaintext"]
    if chosen:
        key, named, correct = compare(key, found, truth, packet["pattern"])
        assert replay(key, named, packet["ciphertext"]) == LENGTHS
    true_size = stage0["size"]
    status = "KEY" if chosen else "KEYLESS" if true_size in proved else "CAPPED/OPEN"
    open_sizes = {str(w): proofs.get(str(w), {}).get("reason", "NO_CHECKED_PROOF")
                  for w in SIZES if w not in proved and
                  proofs.get(str(w), {}).get("status") != "WITNESS" and w != width}
    return dict(record, status=status, true_size=true_size, key_size=width, key_tier=source,
                selected_witness=chosen, correct_characters=correct, checked_sizes=proved,
                open_sizes=open_sizes, proof_rows=proofs,
                read=source == "reader" and correct >= MIN_CORRECT if chosen else False)


def begin_stage1(frozen):
    check(deadline())
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING",
               deadline_awake=min(deadline(), awake() + frozen["resource"]["stage1_awake_s"]))


def run_arm(arm, labels, frozen):
    assert set(labels) <= set(LABELS) and labels
    if arm == "branch":
        assert read(OUT / "BASELINE.json")["read_count"] >= 3
    end = read(OUT / "STAGE1_START.json")["deadline_awake"]
    stage0 = read(OUT / "STAGE0.json")["rows"]
    for label in labels:
        path = case_receipt(arm, label)
        if path.exists():
            continue
        if awake() + reader.RESERVE >= end:
            checkpoint(path.stem, status="UNRUN_AWAKE_CAP", label=label, arm=arm)
            continue
        packet = verify(stage0[label]["sheets"][arm])
        run_full(arm, label, packet, frozen, end)


def seal_and_grade(arm):
    stage0 = read(OUT / "STAGE0.json")["rows"]
    records = [read(case_receipt(arm, label)) for label in LABELS]
    checkpoint(f"SEALED_{arm}", status="SEALED", outputs=[pin(case_receipt(arm, r["label"])) for r in records])
    grades = {r["label"]: grade_full(arm, r["label"], stage0[r["label"]])
              if r["status"] == "SEALED" else r for r in records}
    if arm == "shared":
        n = sum(row.get("read", False) for row in grades.values())
        checkpoint("BASELINE", status="PASS" if n >= 3 else "FAIL", read_count=n, sheets=grades)
        if n < 3:
            finish_stage1({})
    else:
        finish_stage1(grades)


def finish_stage1(branch):
    baseline = read(OUT / "BASELINE.json")
    n = baseline["read_count"]
    counts = {k: sum(r["status"] == k for r in branch.values()) for k in ("KEY", "KEYLESS", "CAPPED/OPEN")}
    reading = ("JOINT TEST" if n >= 3 and counts["KEYLESS"] >= 3 else
               "TOLERANT" if n >= 3 and counts["KEY"] >= 3 else "UNRESOLVED")
    measured = sum(r.get("measured_cpu_s", 0) for r in [*baseline["sheets"].values(), *branch.values()])
    checkpoint("STAGE1", status=reading, baseline_reads=n, branch_sheets=branch,
               branch_counts=counts, branch_not_run=n < 3, stage_cpu_s=measured)


def cut_pattern(rows, lengths):
    return pattern([row[:length] for row, length in zip(rows, lengths, strict=True)], 26)[0]


def stage2_begin(frozen):
    check(deadline())
    assert read(OUT / "STAGE1.json")["status"] == "JOINT TEST"
    end = min(deadline(), awake() + frozen["resource"]["stage2_awake_s"])
    bank_pin = verify(frozen["stage2"]["bank"], LANE1)
    rows = read(OUT / "STAGE0.json")["rows"]
    true = {digest(read(ROOT / r["sheets"]["branch"]["path"])["pattern"]) for r in rows.values()}
    choices = []
    for entry in read(ROOT / bank_pin["path"]):
        if entry["bank"] in {"980 A27_real", "980 A30_real"} and entry["sha256"] not in true:
            assert entry["sha256"] == digest(entry["pattern"])
            choices.append(entry)
            true.add(entry["sha256"])
            if len(choices) == frozen["stage2"]["wrongs_per_sheet"]:
                break
    assert len(choices) == frozen["stage2"]["wrongs_per_sheet"]
    path = GEN / "cut_wrongs.json"
    write(path, choices)
    checkpoint("STAGE2_START", status="RUNNING", deadline_awake=end, bank=bank_pin, wrongs=pin(path))


def run_cut_case(packet, directory, cap, end):
    rows = {}
    start = cpu()
    with patch.object(prover, "remaining", lambda: end - awake() + 180):
        for i, width in enumerate(SIZES):
            available = cap - (cpu() - start)
            if available <= 0 or awake() >= end:
                rows[width] = dict(status="OPEN", width=width, reason="CUT_BUDGET", cpu_s=0)
                continue
            row = prover.solve(dict(packet, width=width), directory / str(width),
                               available / (len(SIZES) - i), end, keep=False)
            rows[width] = row
            if row["status"] == "WITNESS":
                break
    remove_proof_logs(directory)
    return dict(by_size=rows, measured_cpu_s=cpu()-start,
                all_sizes_refuted=len(rows) == len(SIZES)
                and all(r["status"] == "KEYLESS" for r in rows.values()))


def run_cuts(labels, frozen):
    assert read(OUT / "STAGE1.json")["status"] == "JOINT TEST"
    stage = read(OUT / "STAGE2_START.json")
    end = stage["deadline_awake"]
    wrongs = read(ROOT / verify(stage["wrongs"])["path"])
    stage0 = read(OUT / "STAGE0.json")["rows"]
    for label in labels:
        row = stage0[label]
        input_pin = verify(row["sheets"]["branch"])
        packet = read(ROOT / input_pin["path"])
        lengths = row["cross_arm_divergence"]
        crib = cut_pattern(packet["pattern"], lengths)
        targets = [("true", crib, frozen["stage2"]["true_cut_cpu_s"])]
        for i, wrong in enumerate(wrongs, 1):
            targets.append((f"wrong{i}", cut_pattern(wrong["pattern"], lengths),
                            frozen["stage2"]["wrong_cut_cpu_s"]))
        sealed = {}
        for name, prefix, cap in targets:
            run = run_cut_case(dict(packet, pattern=prefix), GEN / "cut" / label / name, cap, end)
            sealed[name] = dict(run, pattern_sha256=digest(prefix), aliases_true=prefix == crib,
                                true_size_status=run["by_size"].get(row["size"], {}).get("status"))
        path = GEN / "cut" / label / "sealed.json"
        write(path, sealed)
        truth = read(ROOT / verify(row["truth"])["path"])["plaintext"]
        matched, recovered = None, None
        if selected := next((r for r in sealed["true"]["by_size"].values() if r["status"] == "WITNESS"), None):
            selected = read(ROOT / verify(selected["witness"])["path"])
            key = make_key(selected["q"], 1, selected["sites"], selected["separator_row"])
            key, named, matched = compare(key, selected["plaintext"], truth, crib)
            assert replay(key, named, packet["ciphertext"]) == LENGTHS
            recovered = sum(i != x for i, x in enumerate(key["row"]))
        checkpoint(f"cut_{label}", status="COMPLETE", label=label, cut_lengths=lengths,
                   removed_cells=[30-w for w in lengths], selected_true_size=recovered,
                   true_correct_characters=matched, true_read=matched is not None and matched >= MIN_CORRECT,
                   rows=sealed, sealed_outputs=pin(path))


def stage2_finish():
    rows = {label: read(OUT / f"cut_{label}.json") for label in LABELS}
    timings = sum(r["measured_cpu_s"] for sheet in rows.values() for r in sheet["rows"].values())
    checkpoint("STAGE2", status="COMPLETE", sheets=rows, stage_cpu_s=timings,
               true_reads=sum(r["true_read"] for r in rows.values()),
               wrongs_refuted=sum(r["all_sizes_refuted"] for sheet in rows.values()
                                  for name, r in sheet["rows"].items() if name.startswith("wrong")))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("begin1", "shared", "branch", "grade-shared",
                                           "grade-branch", "begin2", "cuts", "finish2"))
    parser.add_argument("labels", nargs="*")
    args = parser.parse_args()
    frozen = read(OUT / "FREEZE.json")
    for spec in [*frozen["harness"], *frozen["engine_sources"], *frozen["native_builds"], frozen["reader_plan"]]:
        verify(spec)
    with local_runtime():
        if args.action == "begin1":
            begin_stage1(frozen)
        elif args.action in ("shared", "branch"):
            run_arm(args.action, args.labels, frozen)
        elif args.action.startswith("grade-"):
            seal_and_grade(args.action.removeprefix("grade-"))
        elif args.action == "begin2":
            stage2_begin(frozen)
        elif args.action == "cuts":
            run_cuts(args.labels, frozen)
        elif args.action == "finish2":
            stage2_finish()


if __name__ == "__main__":
    main()
