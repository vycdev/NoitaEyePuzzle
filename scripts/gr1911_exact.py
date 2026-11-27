"""Exact existential test on observed glyphs, banks and conditional copy cells."""

import time

import z3

from gr1911_model import Key, adjacency, certificate, inverse, nodes_for, probe_groups


def build(packet, equal, forks, n, width, bank_size):
    solver = z3.SolverFor("QF_UFBV")
    sort = z3.BitVecSort((n - 1).bit_length())
    sites = [z3.BitVecVal(i, sort) for i in range(n)]
    bits = [z3.Bool(f"bit_{i}") for i in range(n)]
    solver.add(z3.Not(bits[0]))  # Interchange the rows and complement all bits.
    transfer = z3.Function("transfer", z3.BoolSort(), sort, sort)
    move_sites = []
    for bit in (False, True):
        pushed = [transfer(z3.BoolVal(bit), sites[(i + 1) % n]) for i in range(n)]
        moved = [value != post for value, post in zip(pushed, sites, strict=True)]
        solver.add(z3.Distinct(pushed), z3.PbEq([(v, 1) for v in moved], width))
        solver.add(*(z3.ULE(value, sites[-1]) for value in pushed))
        move_sites.append(moved)

    base = [z3.BitVec(f"q_{i}", sort) for i in range(n)]
    solver.add(z3.Distinct(base), *(z3.ULE(v, sites[-1]) for v in base))
    in_bank = z3.Function("in_bank", sort, z3.BoolSort())
    occupied = [in_bank(site) for site in sites]
    solver.add(z3.PbEq([(v, 1) for v in occupied], bank_size))
    solver.add(*(z3.Or(z3.Not(a), z3.Not(b)) for a, b in adjacency(occupied, n)))

    parents, needs, events = nodes_for(packet)
    locations = [{glyph: base[glyph] for glyph in needs[0]}]
    for node, parent_edge in enumerate(parents[1:], start=1):
        parent, emitted = parent_edge
        locations.append({glyph: transfer(bits[emitted], locations[parent][glyph])
                          for glyph in sorted(needs[node])})
    observed = [[locations[node][glyph] for node, glyph in row] for row in events]
    solver.add(*(in_bank(v) for v in set(value for row in observed for value in row)))
    solver.add(*(observed[i][p] == observed[j][q] for (i, p), (j, q) in equal))
    solver.add(*(observed[i][p] != observed[j][q] for (i, p), (j, q) in forks))
    info = dict(prefix_nodes=sum(bool(v) for v in needs), locations=sum(map(len, needs)),
                equality_clauses=len(equal), fork_clauses=len(forks))
    return solver, (sites, bits, transfer, move_sites, base, occupied), info


def solve(packet, equal, forks, *, n=83, width=7, bank_size=27, seconds=6., handoff=False):
    start = time.monotonic()
    cpu = time.process_time()
    solver, (sites, bits, transfer, move_sites, base, occupied), info = build(
        packet, equal, forks, n, width, bank_size)
    built = time.monotonic()
    solver.set(timeout=max(1, int(1000 * (seconds - (built - start)))),
               random_seed=1911, threads=1)
    decision = solver.check()
    result = dict(**info, status="CAPPED", solver_reason=None,
                  build_awake_seconds=round(built - start, 5))
    if decision == z3.unknown:
        result["solver_reason"] = solver.reason_unknown()
    elif decision == z3.unsat:
        result["status"] = "REFUTED"
    else:
        model = solver.model()
        ints = lambda expressions: tuple(model.eval(v, model_completion=True).as_long()
                                         for v in expressions)
        bools = lambda expressions: tuple(int(z3.is_true(model.eval(v, model_completion=True)))
                                          for v in expressions)
        push = tuple(ints(transfer(z3.BoolVal(b), sites[(i + 1) % n])
                          for i in range(n)) for b in (False, True))
        readers = tuple(i for i, selected in enumerate(bools(occupied)) if selected)
        key = Key(inverse(ints(base)), push, bools(bits), readers)
        key.validate(n, width, bank_size)
        result["status"] = "ACCEPTED"
        result["witness"] = certificate(packet, key, equal, forks)
        if handoff:
            result["handoff"] = probe_groups(solver, bits, key.bits, move_sites, start + seconds)
    result["awake_seconds"] = round(time.monotonic() - start, 5)
    result["cpu_seconds"] = round(time.process_time() - cpu, 5)
    return result
