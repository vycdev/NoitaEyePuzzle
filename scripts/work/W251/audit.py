"""Rebuild the six allocation proofs and replay W251's standalone RUP certificate."""

from collections import Counter
from contextlib import ExitStack
import json
import time

from membership import Formula, Membership, Premises, replay_cnf
from origins import BULK, CEILINGS, LENGTHS, ROOT, LiteralOrigins, eye_frame, load_literal_library, prior
from proof_files import build_checker, file_pin, qualify_checker, run_checker, write_cnf, write_rup
from run import RESULTS, cpu, inherited_projection, load_offsets, seed_rows, write_receipt

INHERITED = ("split_1", "split_2", "split_3", "branch_4", "split_5")


def check_primary_trace(raw, digest):
    saved = raw["exclusion"]["trace"]
    if saved["sha256"] != digest["sha256"] or saved["bytes"] != digest["bytes"]:
        raise ValueError("Saved W251 RUP trace changed")


def trace_rows(node):
    if "cut" in node:
        yield from (row for _, row in node["cut"]["rows"])
    else:
        for child in node["children"]:
            yield from trace_rows(child)


def audit_weighted(times, labels, library, proof, budgets, deadline):
    ticks = [times[label] for label in labels]
    with ExitStack() as stack:
        engines = [stack.enter_context(LiteralOrigins(library, ticks, period, ceiling))
                   for period, ceiling in zip(LENGTHS, budgets, strict=True)]
        verifier = Premises(times, labels, budgets, engines, {}, deadline)
        counts = Counter()
        verifier.verify(proof, {}, counts)
    return dict(counts)


def inherit_floor(times, labels, literal, deadline):
    floor_pins = prior.read("prepare")["local_floors"]
    floors = []
    for group, length in enumerate(LENGTHS):
        source = ROOT / f"results/work/W173/one_side_{group}.json"
        pin = file_pin(source)
        if pin["sha256"] != floor_pins[group]["receipt_sha256"]:
            raise ValueError("Inherited marginal floor receipt changed")
        row = json.loads(source.read_text())
        budgets = prior.placement.MENU[group]
        arm, = (item for item in row["arms"] if item["retained_length"] == length)
        if budgets[group] != 15 or arm["status"] != prior.EXCLUDED:
            raise ValueError("Inherited marginal proof uses the wrong scope")
        proof = arm["proof"]
        if "cut" not in proof or any(
                kind in ("disjoint", "fix") or (kind != "box" and row_group != group)
                for kind, row_group, *_ in trace_rows(proof)):
            raise ValueError("Marginal floor depends on the other cycle")
        counts = audit_weighted(times, labels, literal, proof, budgets, deadline)
        if floor_pins[group]["rows"] != counts:
            raise ValueError("Marginal floor has a different integer proof census")
        floors.append({"length": length, "minimum": 16, "counts": counts, "file": pin})
    return floors


def inherited_cells(times, labels, literal, frame_sha, deadline):
    cells = []
    for index, name in enumerate(INHERITED, 1):
        saved = prior.read(name)
        budgets = prior.MENU[index]
        if (saved["status"] != prior.EXCLUDED or saved["ceilings"] != [10, *budgets]
                or saved["frame_sha256"] != frame_sha):
            raise ValueError("An inherited allocation has a different scope")
        proof_receipt = saved["integer_replay"]
        proof = proof_receipt["proof"]
        if prior.prior.digest(proof) != proof_receipt["sha256"]:
            raise ValueError("An inherited allocation proof hash changed")
        counts = audit_weighted(times, labels, literal, proof, budgets, deadline)
        if counts != proof_receipt["rows"]:
            raise ValueError("An inherited allocation has a different integer proof census")
        cells.append({"source": name, "ceilings": [10, *budgets], "counts": counts,
                      "proof_sha256": proof_receipt["sha256"]})
    return cells


def formula_with_sources(model, keys):
    formula = Formula(2 * model.n)
    sources = []
    for key in keys:
        start = len(formula.clauses)
        formula.append_row(model.coefficients(key, CEILINGS))
        sources.extend([key] * (len(formula.clauses) - start))
    return formula, sources


def audit_primary(times, labels, literal, native, binary, raw, deadline):
    ticks = [times[label] for label in labels]
    with ExitStack() as stack:
        model = Membership(ticks, LENGTHS, native, stack, deadline)
        engines = [stack.enter_context(LiteralOrigins(literal, ticks, period, ceiling))
                   for period, ceiling in zip(LENGTHS, CEILINGS, strict=True)]
        keys, _, menu = inherited_projection(model, prior.read("split_0"), deadline)
        if json.loads(json.dumps(menu)) != raw["inherited_menu"]:
            raise ValueError("Fresh replay generated a different inherited menu")
        cuts = seed_rows(engines, {label: index for index, label in enumerate(labels)})
        if json.loads(json.dumps(list(cuts.values()))) != raw["seed_cuts"] or raw["candidates"]:
            raise ValueError("Replay expects the six checked archive seeds and no new cuts")
        keys += list(cuts)
        access = Premises(times, labels, CEILINGS, engines, cuts, deadline)
        premises = access.all_rows(keys, model, CEILINGS)
        formula, sources = formula_with_sources(model, keys)
    cnf_path = BULK / "closure.cnf"
    if (BULK / "closure.drup").is_file():
        raw_path = BULK / "closure.drup"
        check_primary_trace(raw, file_pin(raw_path))
        lines = [line for line in raw_path.read_text().splitlines() if not line.startswith("d ")]
    else:
        lines = (RESULTS / "closure.rup").read_text().splitlines()
    compact = RESULTS / "closure.rup"
    write_cnf(cnf_path, formula.clauses, formula.top)
    write_rup(compact, lines)
    if compact.stat().st_size >= 1_048_576:
        raise ValueError("The additions-only proof exceeds the compact result limit")
    replay = run_checker(binary, cnf_path, compact, timeout=min(20, prior.guard(deadline)))
    if replay["additions"] != raw["exclusion"]["replay"]["rup_additions"]:
        raise ValueError("Independent checker saw a different number of proof additions")

    use_premises = replay["premise_indices"]
    use_inferences = replay["proof_indices"]
    base_slice = [formula.clauses[index] for index in use_premises]
    proof_slice = [lines[index] for index in use_inferences]
    slice_path, slice_proof = BULK / "slice.cnf", BULK / "slice.rup"
    write_cnf(slice_path, base_slice, formula.top)
    write_rup(slice_proof, proof_slice)
    run_checker(binary, cnf_path, slice_proof, timeout=min(20, prior.guard(deadline)))
    run_checker(binary, slice_path, slice_proof, timeout=min(20, prior.guard(deadline)))
    replay_cnf(base_slice, proof_slice, formula.top, deadline)
    touched = {sources[index] for index in use_premises}
    implicated = [{"length": LENGTHS[key[1]], "labels": [labels[index] for index in key[2:]]}
                  for key in cuts if key in touched]
    return {"variables": formula.top, "base_clauses": len(formula.clauses), "premises": premises,
            "base_cnf": file_pin(cnf_path), "compact_proof": file_pin(compact),
            "full_additions": replay["additions"], "slice_additions": len(use_inferences),
            "slice_base_clauses": len(use_premises), "slice_base": file_pin(slice_path),
            "slice_proof": file_pin(slice_proof), "slice_source_rows": dict(Counter(key[0] for key in touched)),
            "slice_seed_cuts": implicated, "slice_checked_on_full_and_reduced_base": True}


def main():
    begun_cpu, begun_wall = cpu(), time.monotonic()
    deadline = time.process_time() + 225
    raw = json.loads((RESULTS / "primary.json").read_text())
    if raw["status"] != "EXCLUDED_SPLIT":
        raise ValueError("The floor audit needs an exact W251 closure")
    binary = build_checker("check_rup_floor")
    checker_control = qualify_checker(binary)
    literal = load_literal_library("literal_origins_floor")
    native = load_offsets()
    times, _, _ = eye_frame()
    labels = sorted(times)
    frame_sha = prior.prior.times_digest(times)
    if frame_sha != raw["frame"]["time_sets_sha256"]:
        raise ValueError("Primary and floor audit differ on the Eye input clock")
    floors = inherit_floor(times, labels, literal, deadline)
    inherited = inherited_cells(times, labels, literal, frame_sha, deadline)
    main_proof = audit_primary(times, labels, literal, native, binary, raw, deadline)
    if prior.MENU != tuple((first, 37 - first) for first in range(16, 22)):
        raise ValueError("Inherited allocations fail to exhaust the 47-site frontier")
    if sum(floor["minimum"] for floor in floors) != 32:
        raise ValueError("Unexpected local minima in the six-allocation reduction")
    result = {"status": "FLOOR_48", "frame_sha256": frame_sha, "lead_split": [10, *CEILINGS],
              "checker_control": checker_control, "marginal_floors": floors,
              "inherited_allocations": inherited, "primary_proof": main_proof,
              "cpu_seconds": cpu() - begun_cpu, "wall_seconds": time.monotonic() - begun_wall,
              "utc": prior.placement.stamp()}
    write_receipt("floor_audit", result)


if __name__ == "__main__":
    main()
