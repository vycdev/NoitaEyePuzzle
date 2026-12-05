"""W359's fixed qualification and six certified Eye decisions."""

import argparse
import resource
from collections import Counter
from time import perf_counter, process_time

from controls import generate, tiny
from decision import (
    binary_witness, canonical, complement, decide, exact_witness, independent_cnf, projection,
)
from framing import (
    DERIVED, GEN, PHASES, RESULTS, digest, exposure, from_physical, indexed, indexed_scan,
    ledger, native_layout, read, save, uninterrupted,
)

ARMS = ("free", "carry")


def command_qualify(part):
    wall = perf_counter()
    if part == "tiny":
        counts = tiny()
        save(RESULTS / "tiny.json", {**counts, "wall_seconds": perf_counter() - wall, "pass": True})
        print(counts, flush=True)
        return
    layout = native_layout()
    outcomes = []
    for seed, role, phase, attempt, packet, truth in generate(layout):
        branches = {}
        for arm in ARMS:
            for p in PHASES:
                start = process_time()
                tape = uninterrupted(indexed(packet, p), arm)
                independent = uninterrupted(indexed_scan(packet, p), arm)
                assert tape == independent
                clauses, top, flags, states = projection(tape)
                other, other_top = independent_cnf(independent)
                assert top == other_top and canonical(clauses) == canonical(other)
                tag = f"synthetic_{seed}_{arm}_{p}"
                row, _ = decide(clauses, top, start + 8, start + 6, tag,
                                lambda model: binary_witness(independent, model, flags, states), other)
                branches[f"{arm}_{p}"] = row
        outcome = {"seed": seed, "role": role, "generating_phase": phase if role != "negative" else None,
                   "attempt": attempt, "branches": branches}
        outcomes.append(outcome)
        save(GEN / f"synthetic_{seed}.json", {"packet": packet, "truth": truth})
        save(GEN / "control_progress.json", outcomes)
        print(seed, role, attempt, [row["status"] for row in branches.values()], flush=True)
    grades = Counter()
    for row in outcomes:
        p = row["generating_phase"]
        roles = row["branches"]
        if row["role"] == "negative":
            grades.update(negative_rejections=sum(r["status"] == "UNSAT" for r in roles.values()))
        elif row["role"] == "restart":
            grades.update(restart_hits=roles[f"free_{p}"]["status"] == "SAT")
        else:
            grades.update(carry_hits=roles[f"carry_{p}"]["status"] == "SAT",
                          carry_free_hits=roles[f"free_{p}"]["status"] == "SAT")
    passed = grades == {"negative_rejections": 72, "restart_hits": 12, "carry_hits": 12, "carry_free_hits": 12}
    save(RESULTS / "controls.json", {"outcomes": outcomes, "grades": grades, "pass": passed,
                                    "wall_seconds": perf_counter() - wall})
    if not passed:
        raise ValueError(f"qualification failed: {dict(grades)}")


def command_framing():
    baseline = RESULTS / "controls.json"
    extra = RESULTS / "timing_qualification.json"
    extended = read(extra) if extra.exists() else {}
    calibrated = read(baseline)["pass"] or (
        extended.get("pass") and extended.get("original_controls_sha256") == digest(baseline)
    )
    if not (read(RESULTS / "tiny.json")["pass"] and calibrated):
        raise ValueError("qualification incomplete")
    main = ledger()
    physical = from_physical()
    assert main == physical
    rows = {}
    for p in PHASES:
        grouped = indexed(main, p)
        assert grouped == indexed_scan(physical, p)
        assert grouped == indexed_scan(physical, p, trim=26)
        rows[str(p)] = exposure(main, grouped)
    assert all(panel[0][1] == 66 for panel in main)
    save(RESULTS / "framing.json", {
        "exposures": rows, "input_sha256": {name: digest(DERIVED / name)
                                           for name in ("messages.json", "trigrams.csv")},
        "protocol_sha256": digest(GEN / "protocol.md"),
        "trigrams_cross_checked": sum(len(row) for panel in main for row in panel),
        "raw_indicators": [panel[0][0] for panel in main], "shared_66_raw_index": 1,
        "same_triplets_when_trim_follows_66": True,
    })


def command_eye(arm, phase):
    start = process_time()
    wall = perf_counter()
    output = RESULTS / f"eye_{arm}_{phase}.json"
    if output.exists():
        raise FileExistsError(output)
    framing = read(RESULTS / "framing.json")
    assert digest(GEN / "protocol.md") == framing["protocol_sha256"]
    assert all(digest(DERIVED / name) == expected for name, expected in framing["input_sha256"].items())
    # Leave the started receipt useful if the OS has to terminate an over-budget call.
    pending = {"status": "UNKNOWN", "reason": "branch did not complete", "arm": arm, "phase": phase}
    save(output, pending)
    resource.setrlimit(resource.RLIMIT_CPU, (419, 420))
    main = indexed(ledger(), phase)
    alternative = indexed_scan(from_physical(), phase)
    assert main == alternative
    tapes = uninterrupted(main, arm)
    independent = uninterrupted(alternative, arm)
    assert tapes == independent
    clauses, top, flags, states = projection(tapes)
    other, other_top = independent_cnf(independent)
    assert top == other_top and canonical(clauses) == canonical(other)
    stem = f"eye_{arm}_{phase}"
    row, witness = decide(clauses, top, start + 418, start + 260, stem,
                          lambda model: binary_witness(independent, model, flags, states), other)
    row.update(arm=arm, phase=phase, triplets=sum(map(len, tapes.values())), tapes=len(tapes),
               independent_base_checked=True)
    if witness:
        path = GEN / f"{stem}_projection.json"
        save(path, witness)
        row["projection"] = {"members": len(witness["members"]), "witness_sha256": digest(path)}
        qualified = {**row, "branch_cpu_seconds": process_time() - start, "wall_seconds": perf_counter() - wall,
                     "complement": {"status": "UNKNOWN", "reason": "complement did not complete"}}
        save(output, qualified)
        selected = set(witness["members"])
        full, top, split, states = complement(independent, selected)
        complement_row, lifted = decide(
            full, top, start + 418, start + 400, f"{stem}_complement",
            lambda model: exact_witness(independent, model, selected, split, states),
        )
        if lifted:
            path = GEN / f"{stem}_complement.json"
            save(path, lifted)
            complement_row["witness_sha256"] = digest(path)
            complement_row["class_sizes"] = Counter(lifted["chart"].values())
        row["complement"] = complement_row
    row.update(branch_cpu_seconds=process_time() - start, wall_seconds=perf_counter() - wall)
    save(output, row)
    print(arm, phase, row["status"], round(row["branch_cpu_seconds"], 3), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    qualify = sub.add_parser("qualify")
    qualify.add_argument("part", choices=("tiny", "full"))
    sub.add_parser("framing")
    eye = sub.add_parser("eye")
    eye.add_argument("arm", choices=ARMS)
    eye.add_argument("phase", type=int, choices=PHASES)
    args = parser.parse_args()
    if args.command == "qualify":
        command_qualify(args.part)
    elif args.command == "framing":
        command_framing()
    else:
        command_eye(args.arm, args.phase)


if __name__ == "__main__":
    main()
