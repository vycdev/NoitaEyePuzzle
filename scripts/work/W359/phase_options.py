"""Exact independent phase choices, with optional sparse departures."""

import argparse
import resource
from collections import Counter
from itertools import combinations, product
from math import comb
from random import Random
from time import perf_counter, process_time

from controls import band
from decision import binary_witness, canonical, complement, decide, exact_witness, replay_binary
from framing import (
    ANCHOR, DERIVED, GEN, LABELS, PHASES, RESULTS, digest, from_physical, indexed, indexed_scan,
    ledger, read, save,
)
from phase_window import counts_and_minimum, literal_paths
from pysat.card import CardEnc, EncType
from pysat.solvers import Minisat22
from shadow import exact_signed

ARMS = ("free", "carry")
SCOPES = ("panel", "row")


def phase_rows(packet, indexer, trim=25):
    phases = [indexer(packet, phase, trim) for phase in PHASES]
    return {(panel, row): options
            for panel, source in enumerate(packet) for row in range(len(source))
            if any(options := tuple(index[panel][row] for index in phases))}


def group_of(key, scope):
    return key[:1] if scope == "panel" else key


def forbidden_slots(literals, target):
    for polarity, limit in ((-1, target + 1), (1, len(literals) - target + 1)):
        for bad in combinations(literals, limit):
            yield tuple(dict.fromkeys(polarity * v for v in bad))


def build(rows, arm, scope, limit=None, labels=LABELS, slots=exact_signed):
    flags = {glyph: v for v, glyph in enumerate(labels, 1)}
    top = len(flags)
    clauses = [(flags[ANCHOR],)]

    def allocate(n):
        nonlocal top
        top += n
        return tuple(range(top - n + 1, top + 1))

    def choose_three():
        variables = allocate(3)
        clauses.append(variables)
        clauses.extend((-a, -b) for a, b in combinations(variables, 2))
        return variables

    groups = {key: choose_three() for key in dict.fromkeys(group_of(key, scope) for key in rows)}
    if limit is not None:
        for phase, base in enumerate(choose_three()):
            departures = [-bits[phase] for bits in groups.values()]
            if len(departures) > limit:
                budget = CardEnc.atmost(departures, limit, top_id=top, encoding=EncType.seqcounter)
                clauses.extend((-base, *clause) for clause in budget.clauses)
                top = max(top, budget.nv)
    ends = {}
    if arm == "carry":
        lengths = Counter(panel for panel, _ in rows)
        for panel, count in lengths.items():
            native = [key for key in rows if key[0] == panel]
            edges = allocate(count + 1)
            ends.update(zip(native, zip(edges[:-1], edges[1:], strict=True), strict=True))

    paths = {}
    for key, options in rows.items():
        paths[key] = []
        for phase, tape in enumerate(options):
            selector = groups[group_of(key, scope)][phase]
            if arm == "carry":
                left, right = ends[key]
                if not tape:
                    clauses.extend(((-selector, -left, right), (-selector, left, -right)))
                    paths[key].append((left,))
                    continue
                states = (left, *allocate(len(tape) - 1), right)
            else:
                states = allocate(len(tape) + 1)
            paths[key].append(states)
            for width in (1, 2):
                for start in range(len(tape) - width + 1):
                    members = [flags[g] for _, triple in tape[start:start + width] for g in triple]
                    literals = (*members, states[start + width], -states[start])
                    clauses.extend((-selector, *clause) for clause in slots(literals, width + 1))
    return list(dict.fromkeys(clauses)), top, flags, groups, paths


def select(rows, choice, arm, scope, paths=None):
    tapes = {}
    states = {}
    for row, options in rows.items():
        phase = choice[group_of(row, scope)]
        tape = options[phase]
        if not tape:
            continue
        key = f"{row[0]}:{row[1]}" if arm == "free" else str(row[0])
        tapes.setdefault(key, []).extend(tape)
        if paths is not None:
            path = paths[row][phase]
            if key not in states:
                states[key] = list(path)
            else:
                # Empty native rows can carry the same bit through an equality
                # between different variables. Check literal continuity on replay.
                states[key].extend(path[1:])
    return tapes, states


def selected_witness(rows, arm, scope, limit, model, flags, groups, paths):
    signed = set(model)
    chosen = {key: next(i for i, v in enumerate(bits) if v in signed) for key, bits in groups.items()}
    tapes, states = select(rows, chosen, arm, scope, paths)
    binary = binary_witness(tapes, model, flags, states)
    used = Counter(chosen.values())
    departures = len(chosen) - max(used.values(), default=0)
    if limit is not None and departures > limit:
        raise ValueError("the phase witness exceeds its departure budget")
    named_phases = {":".join(map(str, key)): value for key, value in chosen.items()}
    return {**binary, "phases": named_phases, "departures": departures}


def improve_rows(rows, witness, arm):
    members = set(witness["members"])
    census = counts_and_minimum(rows, members, arm)
    if any(row["minimum"] is None for row in census.values()):
        raise ValueError("fixed membership lost its known witness")
    for row in census.values():
        choice = dict(zip(rows, row["example"], strict=True))
        tapes, _ = select(rows, choice, arm, "row")
        replay_binary(tapes, members, literal_paths(tapes, members))
    return census


def tiny():
    rng = Random(359301)
    labels = (0, 1, ANCHOR)
    checks = Counter()
    for _ in range(32):
        packet = tuple(tuple(tuple(rng.choice(labels) for _ in range(rng.randrange(1, 7)))
                             for _ in range(2)) for _ in range(2))
        trim = rng.randrange(3)
        rows = phase_rows(packet, indexed, trim)
        assert rows == phase_rows(packet, indexed_scan, trim)
        for arm, scope, limit in product(ARMS, SCOPES, (None, 0, 1, 2)):
            clauses, top, flags, groups, paths = build(rows, arm, scope, limit, labels)
            independent, independent_top, *_ = build(rows, arm, scope, limit, labels, forbidden_slots)
            assert top == independent_top and canonical(clauses) == canonical(independent)
            with Minisat22(bootstrap_with=clauses) as solver:
                for bits in product((False, True), repeat=2):
                    members = {ANCHOR} | {g for g, bit in zip(labels[:2], bits, strict=True) if bit}
                    fixed = [v if g in members else -v for g, v in flags.items()]
                    possible = False
                    histograms = {p: Counter() for p in PHASES}
                    for phases in product(PHASES, repeat=len(groups)):
                        choice = dict(zip(groups, phases, strict=True))
                        if limit is not None and len(phases) - max(Counter(phases).values(), default=0) > limit:
                            continue
                        tapes, _ = select(rows, choice, arm, scope)
                        winner = all(band([sum(g in members for g in triple) for _, triple in tape])
                                     for tape in tapes.values())
                        checks["phase_vectors"] += 1
                        possible |= winner
                        if winner and scope == "row" and limit is None:
                            for nominal in PHASES:
                                histograms[nominal][sum(p != nominal for p in phases)] += 1
                    assert solver.solve(assumptions=fixed) == possible
                    if scope == "row" and limit is None:
                        census = counts_and_minimum(rows, members, arm)
                        assert all(census[p]["histogram"] == histograms[p] for p in PHASES)
                        checks["fixed_membership_histograms"] += len(PHASES)
                    if possible:
                        selected_witness(rows, arm, scope, limit, solver.get_model(), flags, groups, paths)
                    checks["membership_formulas"] += 1
    for seed, arms in ((359000, ("free",)), (359100, ARMS), (359200, ARMS)):
        saved = read(GEN / f"synthetic_{seed}.json")
        rows = phase_rows(saved["packet"], indexed_scan)
        for arm, scope in product(arms, SCOPES):
            if seed == 359200:
                for (p, r, offset), support in zip(saved["truth"]["obstruction_sites"],
                                                   saved["truth"]["supports"], strict=True):
                    for tape in rows[p, r]:
                        core = [g for start, trio in tape if offset <= start <= offset + 11 for g in trio]
                        assert Counter(core) == {g: 3 for g in support}
                        checks["negative_stencils"] += 1
                continue
            clauses, _, flags, groups, paths = build(rows, arm, scope)
            chart = {int(g): c for g, c in saved["truth"]["chart"].items()}
            # The first seed of both positive roles has generating phase zero.
            assumptions = [bits[0] for bits in groups.values()]
            assumptions.extend(v if chart[g] == 0 else -v for g, v in flags.items())
            with Minisat22(bootstrap_with=clauses) as solver:
                assert solver.solve(assumptions=assumptions)
                selected_witness(rows, arm, scope, None, solver.get_model(), flags, groups, paths)
            checks["supplied_full_witnesses"] += 1
    save(RESULTS / "phase_qualification.json", {**checks, "pass": True})
    print(dict(checks), flush=True)


def menu_count(groups, limit):
    if limit is None:
        return 3 ** groups
    if 2 * limit >= groups:
        raise ValueError("departure balls may overlap")
    return 3 * sum(comb(groups, i) * 2 ** i for i in range(limit + 1))


def eye(arm, scope, limit):
    start = process_time()
    wall = perf_counter()
    total, query = (360, 240) if limit is None else (240, 170)
    name = f"phase_{arm}_{scope}" if limit is None else f"departures_{arm}_{limit}"
    output = RESULTS / f"{name}.json"
    if output.exists():
        raise FileExistsError(output)
    assert read(RESULTS / "phase_qualification.json")["pass"]
    framing = read(RESULTS / "framing.json")
    assert all(digest(DERIVED / path) == wanted for path, wanted in framing["input_sha256"].items())
    budget = {"arm": arm, "scope": scope, "limit": limit}
    save(output, {**budget, "status": "UNKNOWN", "reason": "branch did not complete"})
    resource.setrlimit(resource.RLIMIT_CPU, (total - 1, total))
    rows = phase_rows(ledger(), indexed)
    independent_rows = phase_rows(from_physical(), indexed_scan)
    assert rows == independent_rows
    clauses, top, flags, groups, paths = build(rows, arm, scope, limit)
    other, other_top, *_ = build(independent_rows, arm, scope, limit, slots=forbidden_slots)
    assert top == other_top and canonical(clauses) == canonical(other)
    def audit(model):
        witness = selected_witness(independent_rows, arm, scope, limit, model, flags, groups, paths)
        if scope == "row":
            witness["fixed_membership_phase_census"] = improve_rows(independent_rows, witness, arm)
        return witness

    row, witness = decide(clauses, top, start + total - 2, start + query, name, audit, other)
    row.update(budget, phase_groups=len(groups), menu_vectors=menu_count(len(groups), limit))
    if witness:
        path = GEN / f"{name}_projection.json"
        save(path, witness)
        row.update(witness_sha256=digest(path), members=len(witness["members"]),
                   phases=witness["phases"], departures=witness["departures"])
        if scope == "row":
            census = witness["fixed_membership_phase_census"]
            row["fixed_membership_minimum"] = min(r["minimum"] for r in census.values())
            row["fixed_membership_phase_vectors"] = sum(census[0]["histogram"].values())
            row["fixed_membership_phase_census"] = census
    if witness and limit is None:
        save(output, {**row, "branch_cpu_seconds": process_time() - start,
                      "complement": {"status": "UNKNOWN", "reason": "complement did not complete"}})
        choice = {tuple(map(int, key.split(":"))): phase for key, phase in witness["phases"].items()}
        tapes, _ = select(independent_rows, choice, arm, scope)
        selected = set(witness["members"])
        full, top, split, states = complement(tapes, selected)
        full_audit = lambda model: exact_witness(tapes, model, selected, split, states)
        row["complement"], lifted = decide(full, top, start + total - 2, start + total - 20,
                                           f"{name}_complement", full_audit)
        if lifted:
            path = GEN / f"{name}_complement.json"
            save(path, lifted)
            row["complement"].update(witness_sha256=digest(path), class_sizes=Counter(lifted["chart"].values()))
    row.update(branch_cpu_seconds=process_time() - start, wall_seconds=perf_counter() - wall)
    save(output, row)
    print(name, row["status"], round(row["branch_cpu_seconds"], 3), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("qualify")
    runner = sub.add_parser("eye")
    runner.add_argument("arm", choices=ARMS)
    runner.add_argument("scope", choices=SCOPES)
    runner.add_argument("--limit", type=int, choices=(1, 2, 4, 8))
    args = parser.parse_args()
    if args.command == "qualify":
        tiny()
    else:
        eye(args.arm, args.scope, args.limit)


if __name__ == "__main__":
    main()
