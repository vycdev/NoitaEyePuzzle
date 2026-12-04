"""Find an inclusion-minimal subset of the six archived origin cuts."""

from contextlib import ExitStack
import json
import time

from membership import Glucose4, Membership, build_formula, inspect_member, model_member, replay_cnf, solve
from origins import BULK, CEILINGS, LENGTHS, LiteralOrigins, eye_frame, load_literal_library, prior
from proof_files import build_checker, file_pin, qualify_checker, run_checker, write_cnf, write_rup
from run import RESULTS, cpu, inherited_projection, load_offsets, seed_rows, write_receipt


def try_removal(remaining, omitted, base, extra, model, labels, engines, binary, cut_title,
                deadline, ordinal, preferred):
    formula = build_formula(model, [*base, *remaining], CEILINGS)
    with Glucose4(bootstrap_with=formula.clauses, with_proof=True) as solver:
        solver.set_phases(preferred)
        feasible, rounds = solve(solver, deadline - 12)
        if feasible:
            member = model_member(solver, len(labels))
            audit = inspect_member(member, LENGTHS, CEILINGS, engines, extra + remaining, deadline)
            if len(set(omitted[2:]).intersection(member[omitted[1]])) <= 4:
                raise ValueError("Membership also passes the omitted row, contradicting the checked closure")
            return {"status": "CUT_NEEDED", "solver_chunks": rounds, "subset_checks": audit,
                    "membership": [[labels[index] for index in group] for group in member]}
        trace = [line for line in solver.get_proof() if not line.startswith("d ")]
    if not trace or trace[-1] != "0":
        trace.append("0")
    replay = replay_cnf(formula.clauses, trace, formula.top, deadline - 4)
    cnf, proof = BULK / "ablation.cnf", BULK / f"ablation_{ordinal}.rup"
    write_cnf(cnf, formula.clauses, formula.top)
    write_rup(proof, trace)
    independent = run_checker(binary, cnf, proof, timeout=min(20, prior.guard(deadline)))
    if independent["additions"] != replay["rup_additions"]:
        raise ValueError("Ablation proof checkers disagree on closure")
    pinned = {"path": str(proof.relative_to(prior.ROOT)), **file_pin(proof)}
    if pinned["bytes"] < 1_048_576:
        compact = RESULTS / proof.name
        compact.write_bytes(proof.read_bytes())
        pinned["path"] = str(compact.relative_to(prior.ROOT))
    return {"status": "CUT_REDUNDANT", "solver_chunks": rounds, "proof": pinned,
            "cnf": file_pin(cnf), "proof_additions": independent["additions"],
            "proof_slice_premises": len(independent["premise_indices"]),
            "remaining_cuts": [cut_title(key) for key in remaining]}


def main():
    begun_cpu, begun_wall = cpu(), time.monotonic()
    deadline = time.process_time() + 575
    binary = build_checker()
    checker_control = qualify_checker(binary)
    literal = load_literal_library()
    native = load_offsets()
    time_sets, _, _ = eye_frame()
    labels = sorted(time_sets)
    ticks = [time_sets[label] for label in labels]
    original = prior.read("split_0")
    receipt = {"status": "IN_PROGRESS", "checker_control": checker_control, "arms": []}
    with ExitStack() as stack:
        model = Membership(ticks, LENGTHS, native, stack, deadline)
        origins = [stack.enter_context(LiteralOrigins(literal, ticks, length, cap))
                   for length, cap in zip(LENGTHS, CEILINGS, strict=True)]
        base, extra, _ = inherited_projection(model, original, deadline)
        cuts = seed_rows(origins, {label: index for index, label in enumerate(labels)})
        active = list(cuts)
        cut_order = sorted(cuts, key=lambda x: (len(x) - 2, x[1], x[2:]))
        preferred = [(index + 1 + group * len(labels)) * (1 if label in chosen else -1)
                     for group, chosen in enumerate(original["witness"])
                     for index, label in enumerate(labels)]

        def cut_title(key):
            return {"length": LENGTHS[key[1]], "labels": [labels[index] for index in key[2:]]}

        for ordinal, cut in enumerate(cut_order, 1):
            group_start = cpu()
            remaining = [row for row in active if row != cut]
            row = {"ordinal": ordinal, "omitted_cut": cut_title(cut)}
            try:
                arm_deadline = min(deadline, time.process_time() + 97)
                result = try_removal(remaining, cut, base, extra, model, labels, origins, binary,
                                     cut_title, arm_deadline, ordinal, preferred)
                row.update(result)
                if row["status"] == "CUT_REDUNDANT":
                    active = remaining
            except TimeoutError as error:
                row.update(status="UNKNOWN", reason=str(error))
            row["cpu_seconds"] = cpu() - group_start
            receipt["arms"].append(row)
            receipt["retained_cuts"] = [cut_title(key) for key in active]
            write_receipt("ablation", receipt)
            print(json.dumps({key: row[key] for key in ("ordinal", "status", "cpu_seconds")}), flush=True)
        for row in receipt["arms"]:
            if row["status"] != "CUT_NEEDED":
                continue
            for key in active:
                if cut_title(key) == row["omitted_cut"]:
                    continue
                chosen = row["membership"][key[1]]
                if len({labels[index] for index in key[2:]}.intersection(chosen)) > 4:
                    raise ValueError("Earlier counterexample did not survive the final ablation basis")
        receipt["status"] = ("INCLUSION_MINIMAL" if all(row["status"] != "UNKNOWN"
                                                        for row in receipt["arms"]) else "BOUNDED")
    receipt.update(cpu_seconds=cpu() - begun_cpu, wall_seconds=time.monotonic() - begun_wall,
                   utc=prior.placement.stamp())
    write_receipt("ablation", receipt)


if __name__ == "__main__":
    main()
