"""Single-worker finite constraints for the Noita reader bank."""

from collections import defaultdict
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195

from dr1810_data import SHORT


def position(message, clock, count):
    return [SHORT[message] if count == len(SHORT) else str(message + 1), clock + 1]


def bank_clauses(n, k, adjacent):
    bits = list(range(1, n + 1))
    cap = CardEnc.equals(bits, bound=k, encoding=EncType.seqcounter)
    clauses = list(cap.clauses)
    if not adjacent:
        clauses.extend([-bits[i], -bits[(i + 1) % n]] for i in range(n))
    return bits, max(n, cap.nv), clauses


def solve(clauses, deadline, assumptions=()):
    if process_time() >= deadline:
        return None
    with Cadical195() as solver:
        for at in range(0, len(clauses), 2048):
            solver.append_formula(clauses[at:at + 2048])
            if process_time() >= deadline:
                return None
        while process_time() < deadline:
            solver.conf_budget(100)
            verdict = solver.solve_limited(assumptions=assumptions)
            if verdict is not None:
                return verdict if process_time() < deadline else None
    return None


def advance_groups(cipher, tier, n):
    groups = [defaultdict(dict) for _ in range(1 if tier == "B" else len(cipher))]
    for i, body in enumerate(cipher):
        values = groups[0 if tier == "B" else i]
        for t, glyph in enumerate(body):
            values[glyph].setdefault(t % n, (i, t))
    return groups


def advance_formula(groups, n, k, adjacent, deadline):
    bits, allocated, clauses = bank_clauses(n, k, adjacent)
    # Translate the largest pattern to start 0. This removes only a global
    # rotational symmetry. Different groups still share the bank variables.
    anchor = max(((s, g) for s, row in enumerate(groups) for g in row),
                 key=lambda sg: len(groups[sg[0]][sg[1]]), default=None)
    if anchor is None:
        return clauses
    fixed = {(-t) % n for t in groups[anchor[0]][anchor[1]]}
    clauses.extend([bits[r]] for r in sorted(fixed))
    for s, values in enumerate(groups):
        occupied = [[] for _ in range(n)]
        for glyph, phases in sorted(values.items(), key=lambda item: (-len(item[1]), item[0])):
            if process_time() >= deadline:
                return None
            placements = []
            for start in (0,) if (s, glyph) == anchor else range(n):
                sites = {(start - t) % n for t in phases}
                if len(sites | fixed) > k or (s == anchor[0] and glyph != anchor[1] and start == 0):
                    continue
                allocated += 1
                placements.append(allocated)
                occupied[start].append(allocated)
                clauses.extend([-allocated, bits[r]] for r in sorted(sites - fixed))
            clauses.append(placements)
        for lits in occupied:
            if len(lits) > 1:
                enc = CardEnc.atmost(lits, bound=1, top_id=allocated, encoding=EncType.seqcounter)
                clauses.extend(enc.clauses)
                allocated = enc.nv
    return clauses


def advance_check(cipher, tier, cap, *, n=83, k=27, adjacent=True):
    start = process_time()
    deadline = start + cap
    groups = advance_groups(cipher, tier, n)
    verdict = None
    core = None
    count = len(cipher)
    for values in groups:
        for phases in values.values():
            if len(phases) > k:
                core = dict(kind="one glyph exceeds the bank capacity",
                            positions=[position(*p, count) for p in list(phases.values())[:k + 1]])
            if not adjacent:
                for t, p in phases.items():
                    q = phases.get((t + 1) % n)
                    if q is not None:
                        core = dict(kind="adjacent sites required",
                                    positions=[position(*p, count), position(*q, count)])
    if core:
        verdict = False
    else:
        clauses = advance_formula(groups, n, k, adjacent, deadline)
        if clauses is not None:
            verdict = solve(clauses, deadline)
    used = process_time() - start
    if used >= cap:
        verdict, core = None, None
    return {None: "C", True: "F", False: "I"}[verdict], round(used, 6), core
