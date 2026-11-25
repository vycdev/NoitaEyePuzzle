"""Exact SAT comparator for the 7-card synthetic practice bake-off."""
import sys
from collections import defaultdict
from itertools import combinations
from time import process_time

from pysat.solvers import Solver

import zr1750_data as data
from fm1577_common import decrypt


def formula(packet, solver):
    n, sites, messages = (packet[k] for k in ("n", "sites", "ciphertext"))
    variable = 0

    def new():
        nonlocal variable
        variable += 1
        return variable

    def one(values):
        solver.add_clause(values)
        for left, right in combinations(list(values), 2):
            solver.add_clause([-left, -right])

    def state():
        positions = [[new() for _ in range(n)] for _ in range(n)]
        for glyph in positions:
            one(glyph)
        return positions

    bank = data.catalogues(n, tuple(sites))
    row_literals, maps = [], []
    for rows in bank:
        selectors = [new() for _ in rows]
        one(selectors)
        row_literals.append(selectors)
        edges = [defaultdict(list) for _ in range(n)]
        for selector, row in zip(selectors, rows, strict=True):
            for dst, old in enumerate(row):
                edges[(old + 1) % n][dst].append(selector)
        transitions = []
        for edge in edges:
            transitions.append({dst: new() for dst in edge})
            for dst, members in edge.items():
                move = transitions[-1][dst]
                for member in members:
                    solver.add_clause([-member, move])
                solver.add_clause([-move, *members])
        maps.append(transitions)

    prefix_states = {(): state()}
    reset = prefix_states[()]
    for column in zip(*reset, strict=True):
        one(list(column))
    reads, linked = set(), set()
    for glyphs in messages:
        prefix = ()
        for t, emitted in enumerate(glyphs):
            previous = prefix_states[prefix]
            key = (prefix, emitted)
            if key not in reads:
                solver.add_clause([previous[emitted][site] for site in sites])
                reads.add(key)
            prefix += (emitted,)
            if t + 1 == len(glyphs) or prefix in linked:
                continue
            successor = state()
            prefix_states[prefix] = successor
            linked.add(prefix)
            for x, site in enumerate(sites):
                read = previous[emitted][site]
                for glyph in range(n):
                    slots = (site,) if glyph == emitted else range(n)
                    for i in slots:
                        here = previous[glyph][i]
                        for j, move in maps[x][i].items():
                            clause = [-read, -move, successor[glyph][j]]
                            if glyph != emitted:
                                clause.append(-here)
                            solver.add_clause(clause)
    return bank, reset, row_literals, variable, len(reads)


def solve(packet, binary, stats, budget):
    n, sites = packet["n"], packet["sites"]
    start = process_time()
    status, count = "CAPPED", 0
    with Solver(name="cd195") as solver, binary.open("wb") as stream:
        banks, reset, selectors, nvars, trie_edges = formula(packet, solver)
        fmt = data.key_format(packet)
        build_seconds = process_time() - start
        while process_time() - start < budget:
            solver.conf_budget(500)
            verdict = solver.solve_limited()
            if verdict is None:
                continue
            if not verdict:
                status = "COMPLETE"
                break
            model = {v for v in solver.get_model() if v > 0}
            slots = [next(i for i, lit in enumerate(row) if lit in model) for row in reset]
            names = [slots.index(i) for i in range(n)]
            indices = [next(i for i, lit in enumerate(row) if lit in model) for row in selectors]
            actual = [rows[i] for rows, i in zip(banks, indices, strict=True)]
            assert decrypt(packet["ciphertext"], names, actual, sites) is not None
            stream.write(fmt.pack(*names, *indices))
            count += 1
            if stream.tell() >= 256 * 1024 * 1024:
                break
            solver.add_clause([-reset[g][i] for g, i in enumerate(slots)] +
                              [-row[i] for row, i in zip(selectors, indices, strict=True)])
        result = dict(status=status, cpu_seconds=process_time()-start, keys=count,
                      build_seconds=build_seconds, variables=nvars, trie_edges=trie_edges,
                      clauses_after_search=solver.nof_clauses(), **solver.accum_stats())
    data.write(stats, result)


if __name__ == "__main__":
    from pathlib import Path

    packet, binary, stats, budget = sys.argv[1:]
    solve(data.read(packet), Path(binary), Path(stats), float(budget))
