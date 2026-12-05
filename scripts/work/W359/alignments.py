"""Certify a continuing raw clock, a common right-edge tail and two side phases."""

import argparse
import resource
from collections import Counter
from functools import partial
from itertools import product
from random import Random
from time import perf_counter, process_time

from controls import positive
from decision import (
    binary_witness, canonical, complement, decide, exact_witness, independent_cnf, projection,
)
from framing import (
    ANCHOR, DERIVED, GEN, PHASES, RESULTS, TRIM, digest, from_physical, ledger, native_layout,
    indexed, indexed_scan, read, save, uninterrupted,
)
from pysat.solvers import Minisat22

ORIGINS = ("clock", "tail")
ARMS = ("free", "carry")


def aligned(packet, phase, origin, trim=TRIM):
    panels = []
    for panel in packet:
        rows = []
        cursor = 0
        for row in panel:
            local = (phase - cursor) % 3 if origin == "clock" else (len(row) - phase) % 3
            rows.append(tuple((cursor + col, tuple(row[col:col + 3]))
                              for col in range(local, len(row) - 2, 3) if cursor + col >= trim))
            cursor += len(row)
        panels.append(tuple(rows))
    return tuple(panels)


def scan(packet, phase, origin, trim=TRIM):
    output = []
    for panel in packet:
        rows = []
        raw = 0
        for row in panel:
            tape = []
            for col in range(len(row)):
                gap = len(row) - col - 3
                residue = raw if origin == "clock" else gap
                if raw >= trim and gap >= 0 and residue % 3 == phase:
                    tape.append((raw, (row[col], row[col + 1], row[col + 2])))
                raw += 1
            rows.append(tuple(tape))
        output.append(tuple(rows))
    return tuple(output)


def by_side(packet, pair, reader):
    east, west = [reader(packet, phase) for phase in pair]
    return tuple(left if i % 2 == 0 else right
                 for i, (left, right) in enumerate(zip(east, west, strict=True)))


def verify_plant(widths, seed, phase, arm, first, second):
    rng = Random(seed)
    for attempt in range(1, 1025):
        fixture = positive(widths, rng, phase, "restart" if arm == "free" else arm, first, second)
        if fixture:
            break
    else:
        raise ValueError(f"origin plant construction exhausted at {seed}")
    packet, truth = fixture
    assert first(packet, phase) == second(packet, phase)
    tapes = uninterrupted(second(packet, phase), arm)
    clauses, _, flags, states = projection(tapes)
    given = [v if truth["chart"][g] == 0 else -v for g, v in flags.items()]
    with Minisat22(bootstrap_with=clauses) as solver:
        assert solver.solve(assumptions=given)
        binary_witness(tapes, solver.get_model(), flags, states)
    save(GEN / f"alignment_{seed}.json", {"packet": packet, "truth": truth, "attempt": attempt})


def qualify():
    time = process_time()
    widths = native_layout()
    checks = Counter()
    word = (0, 1, ANCHOR) * 5
    for a in range(len(word) + 1):
        for b in range(a, len(word) + 1):
            packet = ((word[:a], word[a:b], word[b:]),)
            for phase, origin, trim in product(PHASES, ORIGINS, range(len(word) + 1)):
                assert aligned(packet, phase, origin, trim) == scan(packet, phase, origin, trim)
                checks["boundary_checks"] += 1
    for i, origin in enumerate(ORIGINS):
        for j, arm in enumerate(ARMS):
            for phase in PHASES:
                seed = 359600 + 100 * i + 10 * j + phase
                first = partial(aligned, origin=origin)
                second = partial(scan, origin=origin)
                verify_plant(widths, seed, phase, arm, first, second)
                checks["known_membership_witnesses"] += 1
    for i, (arm, pair) in enumerate(product(ARMS, ((0, 1), (2, 0)))):
        verify_plant(widths, 359800 + i, pair, arm,
                     partial(by_side, reader=indexed), partial(by_side, reader=indexed_scan))
        checks["side_membership_witnesses"] += 1
    for seed in range(359200, 359212):
        control = read(GEN / f"synthetic_{seed}.json")
        supports = control["truth"]["supports"]
        others = sorted(set(g for support in supports for g in support) - {ANCHOR})
        assert not any(all(sum(g in members for g in support) == 1 for support in supports)
                       for bits in product((False, True), repeat=len(others))
                       for members in [{ANCHOR} | {g for g, bit in zip(others, bits, strict=True) if bit}])
        for origin, phase in product(ORIGINS, PHASES):
            scanned = scan(control["packet"], phase, origin)
            for (p, r, offset), labels in zip(control["truth"]["obstruction_sites"], supports, strict=True):
                counts = Counter(g for start, trio in scanned[p][r] if offset <= start <= offset + 11 for g in trio)
                assert counts == {g: 3 for g in labels}
                checks["negative_stencils"] += 1
    save(RESULTS / "alignment_qualification.json", {**checks, "pass": True, "cpu_seconds": process_time() - time})
    print(dict(checks), flush=True)


def eye(origin, arm, phase, west=None, cutoff=None):
    start = process_time()
    wall = perf_counter()
    if cutoff is not None:
        stem = f"alignment_late_free_{phase}_{cutoff}"
        cap, search, full_search = 120, 80, 105
        first = partial(indexed, phase=phase, trim=cutoff)
        second = partial(indexed_scan, phase=phase, trim=cutoff)
        settings = {"origin": origin, "arm": arm, "phase": phase, "raw_cutoff": cutoff}
    elif west is None:
        stem = f"alignment_{origin}_{arm}_{phase}"
        cap, search, full_search = 120, 90, 105
        first = partial(aligned, phase=phase, origin=origin)
        second = partial(scan, phase=phase, origin=origin)
        settings = {"origin": origin, "arm": arm, "phase": phase}
    else:
        assert phase != west
        stem = f"alignment_side_{arm}_{phase}_{west}"
        cap, search, full_search = 80, 60, 70
        first = partial(by_side, pair=(phase, west), reader=indexed)
        second = partial(by_side, pair=(phase, west), reader=indexed_scan)
        settings = {"origin": origin, "arm": arm, "east": phase, "west": west}
    output = RESULTS / f"{stem}.json"
    if output.exists():
        raise FileExistsError(output)
    assert read(RESULTS / "alignment_qualification.json")["pass"]
    framing = read(RESULTS / "framing.json")
    assert all(digest(DERIVED / path) == wanted for path, wanted in framing["input_sha256"].items())
    save(output, {**settings, "status": "UNKNOWN", "reason": "branch did not complete"})
    resource.setrlimit(resource.RLIMIT_CPU, (cap - 1, cap))
    physical = from_physical()
    primary = first(ledger())
    checked = second(physical)
    assert primary == checked
    if cutoff is not None:
        assert all([len(row) for row in panel[:3]] == [26, 26, 26] for panel in physical)
        by_row = indexed_scan(physical, phase)
        assert checked == tuple(tuple(tape if r >= cutoff // 26 else () for r, tape in enumerate(panel))
                                for panel in by_row)
    tapes = uninterrupted(primary, arm)
    alternative = uninterrupted(checked, arm)
    clauses, top, flags, states = projection(tapes)
    other, other_top = independent_cnf(alternative)
    assert top == other_top and canonical(clauses) == canonical(other)
    row, witness = decide(clauses, top, start + cap - 2, start + search, stem,
                          lambda model: binary_witness(alternative, model, flags, states), other)
    row.update(settings, triplets=sum(map(len, tapes.values())), tapes=len(tapes),
               independent_base_checked=True)
    if witness:
        path = GEN / f"{stem}_projection.json"
        save(path, witness)
        row["projection"] = {"members": len(witness["members"]), "witness_sha256": digest(path)}
        save(output, {**row, "branch_cpu_seconds": process_time() - start,
                      "complement": {"status": "UNKNOWN", "reason": "complement did not complete"}})
        selected = set(witness["members"])
        full, top, split, states = complement(alternative, selected)
        row["complement"], lifted = decide(
            full, top, start + cap - 2, start + full_search, f"{stem}_complement",
            lambda model: exact_witness(alternative, model, selected, split, states),
        )
        if lifted:
            path = GEN / f"{stem}_complement.json"
            save(path, lifted)
            row["complement"].update(witness_sha256=digest(path), class_sizes=Counter(lifted["chart"].values()))
    row.update(branch_cpu_seconds=process_time() - start, wall_seconds=perf_counter() - wall)
    save(output, row)
    print(stem, row["status"], round(row["branch_cpu_seconds"], 3), flush=True)


def late_qualify():
    from phase_window import literal_paths
    from decision import replay_binary

    checks = 0
    for phase in PHASES:
        fixture = read(GEN / f"synthetic_{359000 + phase}.json")
        selected = {int(g) for g, c in fixture["truth"]["chart"].items() if c == 0}
        for cutoff in (52, 78):
            archived = indexed_scan(fixture["packet"], phase)
            direct = indexed(fixture["packet"], phase, cutoff)
            assert direct == tuple(tuple(t if r >= cutoff // 26 else () for r, t in enumerate(panel))
                                   for panel in archived)
            tapes = uninterrupted(direct, "free")
            replay_binary(tapes, selected, literal_paths(tapes, selected))
            checks += 1
    save(RESULTS / "late_qualification.json", {"pass": True, "supplied_membership_witnesses": checks})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("qualify")
    runner = sub.add_parser("eye")
    runner.add_argument("origin", choices=ORIGINS)
    runner.add_argument("arm", choices=ARMS)
    runner.add_argument("phase", type=int, choices=PHASES)
    side = sub.add_parser("side")
    side.add_argument("arm", choices=ARMS)
    side.add_argument("east", type=int, choices=PHASES)
    side.add_argument("west", type=int, choices=PHASES)
    sub.add_parser("late-qualify")
    late = sub.add_parser("late")
    late.add_argument("phase", type=int, choices=PHASES)
    late.add_argument("cutoff", type=int, choices=(52, 78))
    args = parser.parse_args()
    if args.command == "qualify":
        qualify()
    elif args.command == "late-qualify":
        late_qualify()
    elif args.command == "late":
        assert read(RESULTS / "late_qualification.json")["pass"]
        eye("late", "free", args.phase, cutoff=args.cutoff)
    elif args.command == "side":
        eye("side", args.arm, args.east, args.west)
    else:
        eye(args.origin, args.arm, args.phase)


if __name__ == "__main__":
    main()
