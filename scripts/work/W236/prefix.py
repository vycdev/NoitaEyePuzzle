"""Independent integer endpoint-band replay of the anonymous cut model."""

import argparse
import itertools
from time import process_time

from ortools.sat.python import cp_model

from model import ANCHOR, NAMES, PHASES, RESULTS, cut_origin, read, replay_witness, write_json
from qualify import LABELS, options_for
from run import eye_inputs


def band_variables(model, steps, active, identifier):
    if not steps:
        return [], []
    prefix = [model.new_int_var(-2, 2, f"{identifier}_p{i}") for i in range(len(steps) + 1)]
    up = [model.new_bool_var(f"{identifier}_u{i}") for i in range(len(steps))]
    down = [model.new_bool_var(f"{identifier}_d{i}") for i in range(len(steps))]
    initial = model.new_bool_var(f"{identifier}_i")
    model.add(prefix[0] == 0).only_enforce_if(active)
    model.add(up[0] == 0).only_enforce_if(active)
    model.add(down[0] == 0).only_enforce_if(active)
    model.add(up[-1] + down[-1] <= 1).only_enforce_if(active)
    for i, step in enumerate(steps):
        model.add(prefix[i + 1] - prefix[i] == step).only_enforce_if(active)
        for endpoint in prefix[i:i + 2]:
            model.add_linear_constraint(endpoint + initial - up[i] + down[i], 0, 1
                                        ).only_enforce_if(active)
        if i:
            model.add(up[i - 1] <= up[i]).only_enforce_if(active)
            model.add(down[i - 1] <= down[i]).only_enforce_if(active)
    return up, down


def optimizer(seconds):
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.random_seed = 236
    return solver


def audit():
    began = process_time()
    count = 0
    representatives = ((1, 1, 1), (0, 1, 1), (0, 0, 1), (0, 0, 0))
    chart = {0: 0, 1: -1}
    for size in range(5):
        for profile in itertools.product(range(4), repeat=size):
            tape = [representatives[c] for c in profile]
            model = cp_model.CpModel()
            enabled = model.new_bool_var("enabled")
            model.add(enabled == 1)
            up, down = band_variables(model, [c - 1 for c in profile], enabled, "tiny")
            solver = optimizer(0.5)
            response = solver.solve(model)
            cuts = options_for(tape, chart, 1)
            assert response != cp_model.UNKNOWN
            assert (response in (cp_model.OPTIMAL, cp_model.FEASIBLE)) == bool(cuts)
            if cuts:
                cut = next((i for i in range(size)
                            if solver.value(up[i]) or solver.value(down[i])), None)
                assert cut in cuts
            count += 1
    row = {"count_words": count, "cpu_seconds": process_time() - began}
    write_json(RESULTS, "prefix_tiny.json", row)
    print(row, flush=True)


def run(arm):
    started = process_time()
    local = arm == "neighborhood"
    phases = (2,) if local else PHASES
    _, tapes, physical = eye_inputs([phases] * len(NAMES))
    model = cp_model.CpModel()
    membership = {g: model.new_bool_var(f"glyph_{g}") for g in LABELS}
    model.add(membership[ANCHOR] == 1)
    if local:
        source = read(RESULTS / "eye_neighborhood_common_2.json")
        center = set(source["center"])
        radius = source["radius"]
        model.add(sum(1 - var if g in center else var for g, var in membership.items()) <= radius)
    options = []
    for panel, choices in enumerate(tapes):
        found = []
        for phase, tape in choices:
            active = model.new_bool_var(f"phase_{panel}_{phase}")
            steps = [sum(membership[g] for g in triple) - 1 for triple in tape]
            up, down = band_variables(model, steps, active, f"panel_{panel}_{phase}")
            found.append((phase, active, up, down))
        model.add_exactly_one(choice[1] for choice in found)
        options.append(found)
    cap = 30 if local else 70
    solver = optimizer(cap)
    status = solver.solve(model)
    row = {"status": solver.status_name(status), "wall_cap": cap,
           "cpu_seconds": process_time() - started, "branches": solver.num_branches,
           "conflicts": solver.num_conflicts, "variables": len(model.proto.variables),
           "constraints": len(model.proto.constraints)}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        phases_used, cuts = [], []
        for found in options:
            phase, _, up, down = next(choice for choice in found if solver.value(choice[1]))
            phases_used.append(phase)
            cuts.append(next((i for i in range(len(up))
                              if solver.value(up[i]) or solver.value(down[i])), None))
        members = {g for g, var in membership.items() if solver.value(var)}
        if local and len(members ^ center) > radius:
            raise ValueError("endpoint witness outside radius")
        chart = [(g, 0 if g in members else -1) for g in LABELS]
        witness = {"chart": chart, "phases": phases_used, "cuts": cuts}
        trace = replay_witness(tapes, witness, 1, LABELS)
        for panel, item in zip(physical, trace, strict=True):
            item["physical_cut"] = cut_origin(panel, item["phase"], item["cut"])
        row.update(witness=witness, physical_replay=trace)
    write_json(RESULTS, f"eye_prefix_{arm}.json", row)
    print(arm, row["status"], row["cpu_seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "neighborhood", "mixed"))
    args = parser.parse_args()
    if args.stage == "qualify":
        audit()
    else:
        run(args.stage)
