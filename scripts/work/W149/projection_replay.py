"""Independently replay selected uniform wrong-phase exclusions by prefix sums."""

import itertools
from collections import Counter
from time import perf_counter, process_time

import frequency
import run
import common as c
from ortools.sat.python import cp_model

import audit


def projected(sizes, bodies, phase, seconds):
    start = process_time()
    model = cp_model.CpModel()
    member = [model.new_bool_var(f"in_class_{i}") for i in range(sum(sizes))]
    model.add(sum(member) == sizes[2])
    for bi, body in enumerate(bodies):
        initial = model.new_bool_var(f"state_{bi}")
        triples = [body[k:k + 3] for k in range(phase, len(body) - 2, 3)]
        counts = Counter()
        for length, triple in enumerate(triples, start=1):
            counts.update(triple)
            prefix = sum(member[g] * n for g, n in counts.items())
            model.add_linear_constraint(prefix - initial, length - 1, length)
        for width in (2, 4, 8, 16):
            for i in range(len(triples) - width + 1):
                window = Counter(itertools.chain.from_iterable(triples[i:i + width]))
                model.add_linear_constraint(sum(member[g] * n for g, n in window.items()), width - 1, width + 1)

    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 149
    remaining = seconds - (process_time() - start)
    if remaining <= 0:
        return {"status": "unknown", "cpu_seconds": process_time() - start}
    solver.parameters.max_time_in_seconds = remaining
    status = solver.solve(model)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result = {"status": "sat", "members": [g for g, var in enumerate(member) if solver.value(var)]}
    elif status in (cp_model.INFEASIBLE, cp_model.UNKNOWN):
        result = {"status": "unsat" if status == cp_model.INFEASIBLE else "unknown"}
    else:
        raise RuntimeError(solver.response_stats())
    cpu = process_time() - start
    return {"cpu_seconds": cpu, **(result if cpu < seconds else {"status": "unknown"})}


def main():
    start, wall = c.utc(), perf_counter()
    protocol = run.GENERATED / "projection_replay_protocol.md"
    with protocol.open("xb") as f:
        f.write(run.NOTE.read_bytes())
    selection = frequency.sealed("choose")["packets"]
    files = frequency.inputs()
    training = frequency.load("training", files)
    c.save(run.RESULTS / "projection_replay_freeze.json", {
        "utc": c.utc(), "protocol": c.record(protocol),
        "source": c.record(run.SCRIPTS / "projection_replay.py"),
        "selection_seal": c.record(frequency.receipt("choose_seal")),
    })
    totals = Counter()
    for sizes, bodies in c.prior.tiny_cases():
        subsets = list(itertools.combinations(range(sum(sizes)), sizes[2]))
        for phase in range(3):
            legal = [indices for indices in subsets if audit.projected_witness(sizes, bodies, phase, indices)]
            lookup = projected(sizes, bodies, phase, 2)
            assert lookup["status"] == ("sat" if legal else "unsat")
            if legal:
                assert tuple(lookup["members"]) in legal
            totals["tiny_" + lookup["status"]] += 1
    rows = {}
    for case, selection_row in selection.items():
        serial, cell = case.split("_", maxsplit=1)
        if int(serial[1:]) >= 4 or cell.endswith("zipf"):
            continue
        for phase in selection_row["phases"]:
            if phase["attempts"][-1]["method"] != "projection" or phase["status"] != "unsat":
                continue
            p = phase["phase"]
            row = projected(c.SIZES, training[case], p, 8)
            assert row["status"] != "sat", (case, p, row)
            rows[f"{case}/{p}"] = row
            totals["full_" + row["status"]] += 1
    c.save(run.RESULTS / "projection_replay.json", {
        "began_utc": start, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "totals": dict(totals), "queries": rows,
    })
    print(dict(totals), flush=True)


if __name__ == "__main__":
    main()
