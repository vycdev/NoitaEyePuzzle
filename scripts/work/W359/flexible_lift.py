"""Split a fixed projected membership over every compatible native-row phase."""

import argparse
import resource
from collections import Counter
from itertools import combinations, product
from random import Random
from time import perf_counter, process_time

from controls import band, enumerate_one_hot
from decision import canonical, complement, decide, exact_witness
from framing import (
    ANCHOR, DERIVED, GEN, LABELS, RESULTS, digest, from_physical, indexed, indexed_scan, ledger, read, save,
)
from phase_options import phase_rows, select
from pysat.solvers import Minisat22

ARMS = ("free", "carry")


def build(rows, members, arm, labels=LABELS):
    split = {g: v for v, g in enumerate((g for g in labels if g not in members), 1)}
    top = len(split)
    clauses = [tuple(split.values()), tuple(-v for v in split.values())]
    choices, paths = {}, {}

    def allocate(n):
        nonlocal top
        top += n
        return tuple(range(top - n + 1, top + 1))

    ends = {}
    if arm == "carry":
        lengths = Counter(panel for panel, _ in rows)
        for panel, count in lengths.items():
            native = [key for key in rows if key[0] == panel]
            edges = [allocate(2) for _ in range(count + 1)]
            clauses.extend((-a, -b) for a, b in edges)
            ends.update(zip(native, zip(edges[:-1], edges[1:], strict=True), strict=True))

    for key, options in rows.items():
        legal = [(phase, tape) for phase, tape in enumerate(options)
                 if band([sum(g in members for g in trio) for _, trio in tape])]
        gates = allocate(len(legal))
        clauses.append(gates)
        clauses.extend((-a, -b) for a, b in combinations(gates, 2))
        choices[key] = {phase: v for (phase, _), v in zip(legal, gates, strict=True)}
        paths[key] = {}
        for (phase, tape), gate in zip(legal, gates, strict=True):
            if not tape and arm == "carry":
                left, right = ends[key]
                for a, b in zip(left, right, strict=True):
                    clauses.extend(((-gate, -a, b), (-gate, a, -b)))
                paths[key][phase] = (left,)
                continue
            local, _, local_split, local_paths = complement({key: tape}, members, labels)
            assert local_split == split
            local_path = local_paths[key]
            if arm == "carry":
                left, right = ends[key]
                target = (left, *(allocate(2) for _ in local_path[1:-1]), right)
            else:
                target = tuple(allocate(2) for _ in local_path)
            mapping = {v: v for v in split.values()}
            for source, dest in zip(local_path, target, strict=True):
                mapping.update(zip(source, dest, strict=True))
            for clause in local[2:]:
                mapped = tuple(mapping[v] if v > 0 else -mapping[-v] for v in clause)
                clauses.append((-gate, *mapped))
            paths[key][phase] = target
    return list(dict.fromkeys(clauses)), top, split, choices, paths


def witness(rows, arm, members, split, choices, paths, proposed):
    signed = set(proposed)
    selected = {key: next(p for p, gate in options.items() if gate in signed)
                for key, options in choices.items()}
    tapes, states = select(rows, selected, arm, "row",
                           {key: [paths[key].get(p, ()) for p in range(3)] for key in rows})
    exact = exact_witness(tapes, proposed, members, split, states)
    return {**exact, "phases": {":".join(map(str, key)): value for key, value in selected.items()}}


def qualify():
    time = process_time()
    rng = Random(359900)
    labels = (0, 1, 2, ANCHOR)
    checks = Counter()
    for _ in range(24):
        packet = tuple(tuple(tuple(rng.choice(labels) for _ in range(rng.randrange(2, 8)))
                             for _ in range(2)) for _ in range(2))
        trim = rng.randrange(3)
        rows = phase_rows(packet, indexed_scan, trim)
        assert phase_rows(packet, indexed, trim) == rows
        for arm in ARMS:
            for membership in product((False, True), repeat=3):
                members = {ANCHOR} | {g for g, included in zip(labels[:3], membership, strict=True) if included}
                clauses, _, split, choices, paths = build(rows, members, arm, labels)
                with Minisat22(bootstrap_with=clauses) as solver:
                    for colors in product((1, 2), repeat=len(split)):
                        chart = {g: 0 for g in members} | dict(zip(split, colors, strict=True))
                        assumptions = [v if chart[g] == 1 else -v for g, v in split.items()]
                        allowed = False
                        for vector in product(range(3), repeat=len(rows)):
                            tapes, _ = select(rows, dict(zip(rows, vector, strict=True)), arm, "row")
                            allowed |= enumerate_one_hot(tapes, chart)
                            checks["literal_phase_vectors"] += 1
                        assert solver.solve(assumptions=assumptions) == allowed
                        if allowed:
                            witness(rows, arm, members, split, choices, paths, solver.get_model())
                        checks["anchored_colorings"] += 1
    save(RESULTS / "flexible_lift_qualification.json", {**checks, "pass": True, "cpu_seconds": process_time() - time})
    print(dict(checks), flush=True)


def eye(arm):
    start = process_time()
    wall = perf_counter()
    resource.setrlimit(resource.RLIMIT_CPU, (239, 240))
    assert read(RESULTS / "flexible_lift_qualification.json")["pass"]
    prefix = f"phase_{arm}_row"
    prior = read(RESULTS / f"{prefix}.json")
    assert prior["status"] == "SAT"
    saved = GEN / f"{prefix}_projection.json"
    assert digest(saved) == prior["witness_sha256"]
    members = set(read(saved)["members"])
    framing = read(RESULTS / "framing.json")
    assert all(digest(DERIVED / path) == expected for path, expected in framing["input_sha256"].items())
    main = phase_rows(ledger(), indexed)
    physical = phase_rows(from_physical(), indexed_scan)
    assert main == physical
    clauses, top, split, choices, paths = build(main, members, arm)
    checked, check_top, *_ = build(physical, members, arm)
    assert top == check_top and canonical(clauses) == canonical(checked)
    name = f"flexible_lift_{arm}"
    output = RESULTS / f"{name}.json"
    if output.exists():
        raise FileExistsError(output)
    scope = {"arm": arm, "members": len(members), "source_witness_sha256": prior["witness_sha256"],
             "binary_compatible_vectors": prior["fixed_membership_phase_vectors"]}
    save(output, {**scope, "status": "UNKNOWN", "reason": "branch did not complete"})
    row, found = decide(clauses, top, start + 238, start + 170, name,
                        lambda model: witness(physical, arm, members, split, choices, paths, model), checked)
    if found:
        path = GEN / f"{name}_complement.json"
        save(path, found)
        row["full_witness_sha256"] = digest(path)
        row["class_sizes"] = Counter(found["chart"].values())
        row["phases"] = found["phases"]
    row.update(scope, branch_cpu_seconds=process_time() - start, wall_seconds=perf_counter() - wall)
    save(output, row)
    print(name, row["status"], round(row["branch_cpu_seconds"], 3), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("qualify", *ARMS))
    instruction = parser.parse_args().command
    if instruction == "qualify":
        qualify()
    else:
        eye(instruction)
