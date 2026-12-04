"""Determine whether the two retained five-label blocks need cross-cycle competition."""

from contextlib import ExitStack
from itertools import combinations
import json
import time

from membership import Glucose4, Membership, Premises, build_formula, model_member, replay_cnf, solve
from origins import BULK, CEILINGS, LENGTHS, LiteralOrigins, eye_frame, load_literal_library, prior
from proof_files import build_checker, file_pin, run_checker, write_cnf, write_rup
from run import RESULTS, cpu, inherited_projection, load_offsets, seed_rows, write_receipt


def verify_member(model, keys, member, orbits, labels, kind, deadline, retain_quartet=None):
    used = {group * len(labels) + occupant for group, row in enumerate(member) for occupant in row}
    for index, key in enumerate(keys, 1):
        if index % 2048 == 0:
            prior.guard(deadline)
        columns, sign, bound = model.coefficients(key, CEILINGS)
        if sign * sum(column in used for column in columns) > bound:
            raise ValueError("Counterfactual membership violates its integer premises")
    groups = (0,) if kind.startswith("marginal_") else (0, 1)
    omitted = {"retain_35": 1, "retain_37": 0}.get(kind)
    replay_counts = {}
    first_omitted = None
    for group in groups:
        for arity in range(1, (4 if group == omitted or retain_quartet is not None else 5)):
            for index, subset in enumerate(combinations(member[group], arity), 1):
                if index % 1024 == 0:
                    prior.guard(deadline)
                if not orbits[group].fits(subset):
                    raise ValueError("Counterfactual member fails literal subset replay")
            replay_counts[f"length_{LENGTHS[group]}_arity_{arity}"] = index
        if group == omitted or retain_quartet is not None:
            retained = 0
            for index, subset in enumerate(combinations(member[group], 4), 1):
                if index % 1024 == 0:
                    prior.guard(deadline)
                if retain_quartet is not None and retain_quartet(subset):
                    if not orbits[group].fits(subset):
                        raise ValueError("Counterfactual member fails a retained quartet")
                    retained += 1
                elif first_omitted is None and not orbits[group].fits(subset):
                    first_omitted = {"length": LENGTHS[group],
                                     "labels": [labels[occupant] for occupant in subset],
                                     "origin_cover": orbits[group].cover(subset)}
                    if retain_quartet is None:
                        break
            replay_counts[f"length_{LENGTHS[group]}_retained_quartets"] = retained
            if first_omitted is None:
                raise ValueError("Omitted-side quartet fit contradicts the full proof")
    return {"status": "WITNESS", "memberships": [[labels[x] for x in member[g]] for g in groups],
            "subset_checks": replay_counts, "first_omitted_quartet": first_omitted}


def run_arm(kind, keys, model, labels, orbits, verifier, binary, preferred, deadline, retain_quartet=None):
    formula = build_formula(model, keys, CEILINGS)
    with Glucose4(bootstrap_with=formula.clauses, with_proof=True) as solver:
        solver.set_phases(preferred)
        yes, rounds = solve(solver, deadline - 12)
        if yes:
            member = model_member(solver, len(labels))
            return {"solver_chunks": rounds,
                    **verify_member(model, keys, member, orbits, labels, kind, deadline, retain_quartet)}
        lines = [line for line in solver.get_proof() if not line.startswith("d ")]
    if not lines or lines[-1] != "0":
        lines.append("0")
    premises = verifier.all_rows(keys, model, CEILINGS)
    replay = replay_cnf(formula.clauses, lines, formula.top, deadline - 5)
    cnf, proof = BULK / f"{kind}.cnf", BULK / f"{kind}.rup"
    write_cnf(cnf, formula.clauses, formula.top)
    write_rup(proof, lines)
    independent = run_checker(binary, cnf, proof, timeout=min(20, prior.guard(deadline)))
    if independent["additions"] != replay["rup_additions"]:
        raise ValueError("Independent checker saw a different proof length")
    pinned = {"path": str(proof.relative_to(prior.ROOT)), **file_pin(proof)}
    if pinned["bytes"] < 1_048_576:
        compact = RESULTS / proof.name
        compact.write_bytes(proof.read_bytes())
        pinned["path"] = str(compact.relative_to(prior.ROOT))
    return {"status": "EXCLUDED", "solver_chunks": rounds, "premises": premises, "proof": pinned,
            "cnf": file_pin(cnf), "proof_additions": independent["additions"],
            "reason_trace_premises": len(independent["premise_indices"])}


def main():
    begun_cpu, begun_wall = cpu(), time.monotonic()
    deadline = time.process_time() + 275
    ablation = json.loads((RESULTS / "ablation.json").read_text())
    if ablation["status"] != "INCLUSION_MINIMAL" or len(ablation["retained_cuts"]) != 2:
        raise ValueError("This follow-up expects the two replayed retained seed cuts")
    binary = build_checker("check_rup_attribution")
    literal = load_literal_library("literal_origins_attribution")
    native = load_offsets()
    demands, _, _ = eye_frame()
    labels = sorted(demands)
    indices = {label: index for index, label in enumerate(labels)}
    ticks = [demands[label] for label in labels]
    original = prior.read("split_0")
    preferred = [(index + 1 + group * len(labels)) * (1 if label in chosen else -1)
                 for group, chosen in enumerate(original["witness"])
                 for index, label in enumerate(labels)]
    result = {"status": "COMPLETE", "arms": []}
    with ExitStack() as stack:
        model = Membership(ticks, LENGTHS, native, stack, deadline)
        orbits = [stack.enter_context(LiteralOrigins(literal, ticks, length, cap))
                  for length, cap in zip(LENGTHS, CEILINGS, strict=True)]
        base, _, _ = inherited_projection(model, original, deadline)
        all_cuts = seed_rows(orbits, indices)
        cuts = [("quint", 0, *(indices[x] for x in cut["labels"])) for cut in ablation["retained_cuts"]]
        if any(cut not in all_cuts for cut in cuts):
            raise ValueError("Unregistered premise in the retained basis")
        verifier = Premises(demands, labels, CEILINGS, orbits, all_cuts, deadline)
        for kind in ("marginal_35", "retain_35", "retain_37"):
            started = cpu()
            deadline_arm = min(deadline, time.process_time() + 82)
            verifier.deadline = deadline_arm
            if kind == "marginal_35":
                reduced = [key for key in base if key[0] not in ("disjoint", "box") and key[1] == 0]
            else:
                omitted = 1 if kind == "retain_35" else 0
                reduced = [key for key in base
                           if not (key[1] == omitted and key[0] in ("quartet", "quartet_block"))]
            try:
                arm = run_arm(kind, reduced + cuts, model, labels, orbits, verifier, binary, preferred,
                              deadline_arm)
            except TimeoutError as error:
                arm = {"status": "UNKNOWN", "reason": str(error)}
                result["status"] = "BOUNDED"
            arm.update(kind=kind, cpu_seconds=cpu() - started)
            result["arms"].append(arm)
            if kind == "marginal_35" and arm["status"] != "WITNESS":
                break
    result.update(cpu_seconds=cpu() - begun_cpu, wall_seconds=time.monotonic() - begun_wall,
                  utc=prior.placement.stamp())
    write_receipt("attribution", result)


if __name__ == "__main__":
    main()
