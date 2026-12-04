"""Independent endpoint-band projection for the W274 branch menu."""

import argparse
import hashlib
import itertools
import json
from random import Random
from time import perf_counter, process_time

from ortools.sat.python import cp_model

import split_reset as split

prior, w252 = split.prior, split.w252
WINDOWS = (4, 8, 16)
EYE_WALL_CAP = 120


def add_tape(model, steps, active, domain, name):
    """Both endpoints of a triplet live in one width-one band."""
    count = len(steps)
    if not count:
        if None not in domain:
            model.add(active == 0)
        return ()
    prefix = [model.new_int_var(-2, 2, f"{name}_prefix_{i}") for i in range(count + 1)]
    past = [model.new_bool_var(f"{name}_past_{i}") for i in range(count)]
    before = model.new_int_var(-1, 0, f"{name}_before")
    after = model.new_int_var(-2, 1, f"{name}_after")
    model.add(prefix[0] == 0)
    model.add(past[0] == 0)
    if None not in domain:
        model.add(past[-1] == 1).only_enforce_if(active)
    for i, step in enumerate(steps):
        model.add(prefix[i + 1] == prefix[i] + step).only_enforce_if(active)
        for endpoint in prefix[i:i + 2]:
            model.add_linear_constraint(endpoint - before, 0, 1).only_enforce_if(active, ~past[i])
            model.add_linear_constraint(endpoint - after, 0, 1).only_enforce_if(active, past[i])
        if i:
            if i in domain:
                model.add(past[i - 1] <= past[i])
            else:
                model.add(past[i - 1] == past[i])
    windows = {(first, first + width) for width in WINDOWS for first in range(count - width + 1)}
    windows.add((0, count))
    for first, stop in sorted(windows):
        between = past[stop - 1] - past[first]
        delta = prefix[stop] - prefix[first]
        model.add(delta <= 1 + between).only_enforce_if(active)
        model.add(-delta <= 1 + between).only_enforce_if(active)
    return past


def assemble(tapes, labels, anchor, branch):
    model = cp_model.CpModel()
    membership = {g: model.new_bool_var(f"member_{g}") for g in labels}
    model.add(membership[anchor] == 1)
    panels = []
    for i, options in enumerate(tapes):
        selected = []
        for phase, tape in options:
            if i == split.W1 and phase != branch.phase:
                continue
            active = model.new_bool_var(f"phase_{i}_{phase}")
            domain = (branch.cuts(len(tape)) if i == split.W1 else (None, *range(1, len(tape))))
            steps = [sum(membership[g] for g in triple) - 1 for triple in tape]
            past = add_tape(model, steps, active, domain, f"tape_{i}_{phase}")
            selected.append((phase, active, past))
        model.add_exactly_one(active for _, active, _ in selected)
        panels.append(selected)
    return model, membership, panels


def solve(model, cap, seed=274):
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = seed
    solver.parameters.max_time_in_seconds = cap
    return solver, solver.solve(model)


def extract(solver, membership, panels):
    phases, cuts = [], []
    for selected in panels:
        phase, past = next((p, b) for p, gate, b in selected if solver.boolean_value(gate))
        phases.append(phase)
        cuts.append(next((i for i, bit in enumerate(past) if solver.boolean_value(bit)), None))
    return {"chart": [(g, 0 if solver.boolean_value(var) else -1) for g, var in membership.items()],
            "phases": phases, "cuts": cuts}


def qualify():
    begin = process_time()
    count_signed_words = 0
    representatives = [(1, 1, 1), (0, 1, 1), (0, 0, 1), (0, 0, 0)]
    chart = {0: 0, 1: -1}
    for size in range(1, 5):
        for profile in itertools.product(range(4), repeat=size):
            tape = [representatives[c] for c in profile]
            legal = set(w252.literal_cut_options(tape, chart, 1))
            for branch in split.BRANCHES[:3]:
                model = cp_model.CpModel()
                active = model.new_bool_var("active")
                model.add(active == 1)
                domain = branch.cuts(size)
                past = add_tape(model, [c - 1 for c in profile], active, domain, "tiny")
                solver, code = solve(model, 1)
                if code not in (cp_model.OPTIMAL, cp_model.INFEASIBLE):
                    raise ValueError("tiny prefix case did not decide")
                feasible = code == cp_model.OPTIMAL
                if feasible != bool(legal.intersection(domain)):
                    raise ValueError("prefix-band decision does not match tiny literal cut enumeration")
                if feasible:
                    cut = next((i for i, bit in enumerate(past) if solver.boolean_value(bit)), None)
                    if cut not in legal or cut not in domain:
                        raise ValueError("prefix-band returned an illegal cut")
                count_signed_words += 1
    rng = Random(274402)
    labels = tuple(range(4))
    anchored = [dict(enumerate((0, *tail))) for tail in itertools.product((0, -1), repeat=3)]
    joint = 0
    for _ in range(64):
        bodies = [rng.choices(labels, k=rng.randrange(9, 23)) for _ in range(3)]
        tapes = prior.make_tapes(bodies, [(0,), split.PHASES, split.PHASES], trim=0)
        for branch in split.BRANCHES:
            w1 = dict(tapes[split.W1])[branch.phase]
            feasible = any(
                set(w252.literal_cut_options(w1, chart, 1)).intersection(branch.cuts(len(w1)))
                and all(any(w252.literal_cut_options(tape, chart, 1) for _, tape in tapes[i])
                        for i in (0, 2)) for chart in anchored
            )
            model, membership, saved = assemble(tapes, labels, 0, branch)
            solver, code = solve(model, 1)
            if code not in (cp_model.OPTIMAL, cp_model.INFEASIBLE) or (code == cp_model.OPTIMAL) != feasible:
                raise ValueError("joint prefix-band result disagrees with anchored chart oracle")
            if feasible:
                witness = extract(solver, membership, saved)
                split.require_branch(witness, branch, tapes)
                prior.replay_witness(tapes, witness, 1, labels, anchor=0)
            joint += 1
    return {"status": "PASS", "signed_word_branch_checks": count_signed_words,
            "joint_chart_phase_cut_checks": joint, "cpu_seconds": process_time() - begin}


def eye(resume=False):
    started = perf_counter()
    _, arrays, tapes, physical, framing = split.eye_inputs()
    framed = prior.read(split.RESULTS / "framing.json")
    if arrays != tapes or framing["inputs"] != framed["inputs"]:
        raise ValueError("independent CP-SAT framing differs from the original audit")
    saved = prior.read(split.RESULTS / "endpoint_bands.json") if resume else {}
    rows = saved.get("results", [])
    if ([row["branch"] for row in rows] != [branch.name for branch in split.BRANCHES[:len(rows)]] or
            any(row["wall_cap"] != EYE_WALL_CAP for row in rows)):
        raise ValueError("saved endpoint-band rows do not match the original menu")
    for branch in split.BRANCHES[len(rows):]:
        model, membership, panels = assemble(tapes, split.LABELS, split.ANCHOR, branch)
        begin = process_time()
        solver, code = solve(model, EYE_WALL_CAP)
        row = {"branch": branch.name, "native_status": solver.status_name(code), "wall_cap": EYE_WALL_CAP,
               "solve_wall": solver.wall_time, "solve_cpu": process_time() - begin,
               "variables": len(model.proto.variables), "constraints": len(model.proto.constraints),
               "conflicts": solver.num_conflicts, "decisions": solver.num_branches, "status": "UNKNOWN"}
        if code in (cp_model.OPTIMAL, cp_model.FEASIBLE) and solver.wall_time <= EYE_WALL_CAP:
            witness = extract(solver, membership, panels)
            split.require_branch(witness, branch, tapes)
            row["physical_replay"] = split.band_replay(tapes, physical, witness, classes=1)
            row["witness"] = witness
            row["status"] = "SAT"
        rows.append(row)
        split.write_json("endpoint_bands.json", {"results": rows,
                         "wall_seconds": saved.get("wall_seconds", 0) + perf_counter() - started})
        print(branch.name, row["status"], row["native_status"], round(row["solve_cpu"], 3), flush=True)


def follow_alternate_witnesses():
    primary = prior.read(split.RESULTS / "eye.json")
    if any(row["status"] == "SAT" for row in primary["full"]):
        return
    alternate = prior.read(split.RESULTS / "endpoint_bands.json")["results"]
    candidates = []
    for branch in split.BRANCHES:
        tested = {tuple(row["witness"]["phases"]) for row in primary["projection"]
                  if row["branch"] == branch.name and row["status"] == "SAT"}
        for row in alternate:
            if row["branch"] == branch.name and row["status"] == "SAT":
                phases = tuple(row["witness"]["phases"])
                if phases not in tested:
                    candidates.append((branch, phases))
    if not candidates:
        return
    used = sum(row["rup"]["cpu_seconds"] + 1 for row in primary["projection"] if "rup" in row)
    used += sum(row["solve_cpu"] + 5 for row in primary["full"])
    used += 5 * sum(row["status"] == "SAT" for row in primary["projection"])
    remaining = max(0, split.REPLAY_CAP - used)
    _, original, reconstructed, physical, _ = split.eye_inputs()
    followed = split.full_followups(original, reconstructed, physical, candidates, remaining,
                                     receipt_name="endpoint_full_partial.json")
    split.write_json("endpoint_full.json", {"initial_reserve_used_conservatively": used,
                                           "initial_reserve_remaining": remaining,
                                           "attempts": followed})


def audit_saved():
    _, arrays, tapes, physical, framing = split.eye_inputs()
    saved_framing = prior.read(split.RESULTS / "framing.json")
    if arrays != tapes or framing["inputs"] != saved_framing["inputs"]:
        raise ValueError("endpoint-band audit framing differs from the original audit")
    checked = {}
    saved = prior.read(split.RESULTS / "endpoint_bands.json")["results"]
    for branch, row in zip(split.BRANCHES, saved, strict=True):
        model, _, _ = assemble(tapes, split.LABELS, split.ANCHOR, branch)
        if (row["branch"], row["variables"], row["constraints"], row["wall_cap"]) != (
                branch.name, len(model.proto.variables), len(model.proto.constraints), EYE_WALL_CAP):
            raise ValueError("independently rebuilt endpoint-band model differs from its receipt")
        if "witness" in row:
            split.require_branch(row["witness"], branch, tapes)
            trace = split.band_replay(tapes, physical, row["witness"], classes=1)
            if json.loads(json.dumps(trace)) != row["physical_replay"]:
                raise ValueError("saved endpoint-band witness does not replay")
        checked[branch.name] = hashlib.sha256(str(model.proto).encode()).hexdigest()
    split.write_json("endpoint_audit.json", {"regenerated_model_text_sha256": checked})
    print("independent endpoint-band model replay", len(checked), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--full", action="store_true", help="follow verified alternate witnesses")
    mode.add_argument("--resume", action="store_true", help="keep the consecutive branch checkpoints")
    mode.add_argument("--audit", action="store_true", help="rebuild the saved endpoint-band branch models")
    args = parser.parse_args()
    split.prepare()
    if args.full:
        follow_alternate_witnesses()
        return
    if args.audit:
        audit_saved()
        return
    if args.resume:
        if prior.read(split.RESULTS / "endpoint_qualification.json")["status"] != "PASS":
            raise ValueError("endpoint-band qualification must pass before reading Eye inputs")
    else:
        qualification = qualify()
        split.write_json("endpoint_qualification.json", qualification)
        print("qualified endpoint bands", qualification, flush=True)
    eye(resume=args.resume)


if __name__ == "__main__":
    main()
