"""Find small January obstructions measured in original directed-time link premises."""

import argparse
import json
import math
import resource
from bisect import bisect_right
from collections import Counter
from itertools import combinations, product
from time import process_time

from commute_linear import (
    BudgetReached, Echelon, add_scaled, checkpoint, dense_rref, independent_prefix_replay,
)
from run_commute import (
    CATALOGUE_CPU, PRIME, RECIPES, RESULTS, TARGET, catalogue_inputs, eye_inputs, save,
)
from graph import action_words, build_graph, replay_incidence

CATALOGUE = "january_50_5"


def equation(a, b, rows, card_index, prime):
    variables = {}
    for (p, t), signed in ((a, 1), (b, -1)):
        assert t > 0
        after = card_index[rows[p][t - 1]]
        before = card_index[rows[p][t - 2]] if t > 1 else 0
        add_scaled(variables, {after: 1}, signed, prime)
        add_scaled(variables, {before: 1}, -signed, prime)
    return variables


def possible_support(once):
    rest = once & (once - 1)
    return not (once & 1 or rest & (rest - 1))


def eligible_small(supports, size, deadline):
    for n, subset in enumerate(combinations(range(len(supports)), size)):
        if n % 4096 == 0:
            checkpoint(deadline)
        once = aggregate = 0
        for i in subset:
            support = supports[i]
            once = (once & ~support) | (support & ~aggregate)
            aggregate |= support
        if possible_support(once):
            yield subset


def eligible_indexed_quadruples(supports, deadline):
    tables = []
    incidence = [0] * max(mask.bit_length() for mask in supports)
    for i, j in combinations(range(len(supports)), 2):
        union, once = supports[i] | supports[j], supports[i] ^ supports[j]
        marker = 1 << len(tables)
        tables.append((i, j, union, once))
        cursor = union
        while cursor:
            bit = cursor & -cursor
            incidence[bit.bit_length() - 1] |= marker
            cursor ^= bit
    left_indices = [i for i, _, _, _ in tables]
    all_pairs = (1 << len(tables)) - 1
    for i, j, union, once in tables:
        checkpoint(deadline)
        unique = [bit for bit in range(len(incidence)) if once & (1 << bit)]
        choose = max(0, len(unique) - 2)
        if not choose:
            candidates = all_pairs
        else:
            candidates = 0
            for variables in combinations(unique, choose):
                bucket = all_pairs
                for variable in variables:
                    bucket &= incidence[variable]
                candidates |= bucket
        candidates &= all_pairs << bisect_right(left_indices, j)
        while candidates:
            bit = candidates & -candidates
            k, l, other_union, other_once = tables[bit.bit_length() - 1]
            if possible_support((once & ~other_union) | (other_once & ~union)):
                yield i, j, k, l
            candidates ^= bit


def eligible_literal(supports, size, deadline):
    """Independently count columns that occur exactly once for each subset."""
    for n, prefix in enumerate(combinations(range(len(supports)), size - 1)):
        if n % 256 == 0:
            checkpoint(deadline)
        any_vars = repeated = 0
        for i in prefix:
            repeated |= any_vars & supports[i]
            any_vars |= supports[i]
        for j in range(prefix[-1] + 1 if prefix else 0, len(supports)):
            tail = supports[j]
            unique = (any_vars | tail) & ~(repeated | (any_vars & tail))
            if not unique & 1:
                rest = unique & (unique - 1)
                if rest & (rest - 1) == 0:
                    yield (*prefix, j)


def collision(slices, prime):
    """Find a glyph pair with identical sparse residuals and return its row combination."""
    basis = Echelon(prime)
    visible = sorted(set().union(*slices) - {0})
    for i, row in enumerate(slices):
        basis.insert(row.copy(), i)
    seen = {}
    for var in visible:
        residual, _ = basis.reduce({var: 1})
        old = seen.setdefault(tuple(sorted(residual.items())), var)
        if old != var:
            remainder, proof = basis.reduce({old: 1, var: prime - 1})
            assert not remainder
            return (old, var), proof
    return None


def independent_collision(slices, prime):
    universe = sorted(set().union(*slices))
    matrix = [[equation.get(var, 0) for var in universe] for equation in slices]
    reduced, pivots = dense_rref(matrix, len(universe), prime)
    free = sorted(set(range(len(universe))) - set(pivots))
    signatures = {column: tuple(int(column == var) for var in free) for column in free}
    for col, row in zip(pivots, reduced):
        signatures[col] = tuple(-row[var] % prime for var in free)
    visible = [signatures[col] for col, var in enumerate(universe) if var]
    return len(set(visible)) != len(visible)


def minimum_search(equations, other_equations, prime, deadline, results):
    supports = [sum(1 << i for i in row) for row in equations]
    assert supports == [sum(1 << i for i in row) for row in other_equations]
    for size in range(1, min(4, len(equations)) + 1):
        iterator = (eligible_indexed_quadruples(supports, deadline) if size == 4
                    else eligible_small(supports, size, deadline))
        candidates, hits = set(), {}
        for subset in iterator:
            candidates.add(subset)
            proof = collision([equations[i] for i in subset], prime)
            if proof is not None:
                hits[subset] = proof
        other_candidates, other_hits = set(), set()
        for subset in eligible_literal(supports, size, deadline):
            other_candidates.add(subset)
            if independent_collision([other_equations[i] for i in subset], prime):
                other_hits.add(subset)
        assert candidates == other_candidates and set(hits) == other_hits
        results.append({"size": size, "subsets": math.comb(len(equations), size),
                        "structural_survivors": len(candidates), "collision_subsets": len(hits)})
        if hits:
            first = min(hits)
            assert len(hits[first][1]) == size
            return first, hits[first]
    return None


def sparse_words(rows, pairs):
    adjacency = {(p, t): set() for p, row in enumerate(rows) for t in range(len(row))}
    for a, b in pairs:
        adjacency[a].add(b)
        adjacency[b].add(a)
    labels = {}
    for root in sorted(adjacency):
        if root in labels:
            continue
        labels[root] = root
        frontier = [root]
        while frontier:
            for site in adjacency[frontier.pop()]:
                if site not in labels:
                    labels[site] = root
                    frontier.append(site)
    return action_words(rows, labels)


def proof_record(framed, csv, csv_rows, edges, origins, indices, solved, cards, prime):
    (first, second), proof = solved
    link_refs, terms = [], Counter()
    keep = []
    for position, coefficient in sorted(proof.items()):
        pair = edges[indices[position]]
        keep.append(pair)
        a, b = pair
        assert origins[pair]
        link_refs.append({"cells": pair, "coefficient": coefficient, "origins": sorted(origins[pair])})
        for (p, t), signed in ((a, coefficient), (b, -coefficient)):
            terms[p, t] += signed
            if t > 1:
                terms[p, t - 1] -= signed
    cert = {"cards": [cards[first - 1], cards[second - 1]],
            "terms": [[p, t, coeff % prime] for (p, t), coeff in sorted(terms.items()) if coeff % prime]}
    actions = sparse_words(csv, keep)
    assert actions == sparse_words(framed, keep)
    checked = independent_prefix_replay([cert], actions, csv_rows, prime)
    return {"certificate": cert, "link_count": len(link_refs), "replayed_prefix_rows": checked,
            "links": link_refs}


def controls():
    rows = ((0, 1, 2, 0, 3, 4), (1, 0, 4))
    edges = (((0, 2), (0, 3)), ((0, 3), (0, 4)), ((0, 5), (0, 6)))
    index = {glyph: glyph + 1 for glyph in range(5)}
    equations = [equation(a, b, rows, index, 5) for a, b in edges]
    evaluated = {}
    for size in range(1, 4):
        for subset in combinations(range(len(edges)), size):
            known = {(a, b) for a, b in combinations(range(1, 6), 2)}
            for vals in product(range(5), repeat=6):
                if all(sum(vals[col] * coef for col, coef in equations[i].items()) % 5 == 0
                       for i in subset):
                    known = {(a, b) for a, b in known if vals[a] == vals[b]}
            actual = collision([equations[i] for i in subset], 5)
            assert bool(known) == bool(actual)
            evaluated[str(subset)] = len(known)
    steps = []
    chosen, _ = minimum_search(equations, equations, 5, float("inf"), steps)
    assert len(chosen) == 2
    extended = [*equations, {0: 1, 1: 4}, {0: 1, 2: 4}]
    supports = [sum(1 << i for i in row) for row in extended]
    assert set(eligible_indexed_quadruples(supports, float("inf"))) == set(
        eligible_literal(supports, 4, float("inf")))
    return {"exhaustive_5_site_subsets": evaluated, "minimum_links": len(chosen), "search": steps}


def run_scope(framed, csv, patterns, scope, pattern_receipt, deadline):
    rows, csv_rows = (tuple(row[1:] for row in source) for source in (framed, csv))
    primary = build_graph(framed, patterns, scope, TARGET, False)
    incidence = replay_incidence(csv, patterns, scope, TARGET, False)
    edges = sorted(primary.edges)
    assert set(edges) == {pair for sites in incidence.columns.values()
                          for pair in combinations(sorted(sites), 2)}
    for pair in edges:
        assert primary.edges[pair] == incidence.origins(*pair)
    cards = sorted(set().union(*rows))
    card_index = {card: i for i, card in enumerate(cards, 1)}
    equations = [equation(*pair, rows, card_index, PRIME) for pair in edges]
    alternate = [equation(*pair, csv_rows, card_index, PRIME) for pair in edges]
    assert equations == alternate
    checked = []
    data = {"direct_links": len(edges), "checked_sizes": checked}
    try:
        found = minimum_search(equations, alternate, PRIME, deadline, checked)
    except BudgetReached:
        data["exhaustive_search_capped"] = True
        found = None
    if found:
        indices, solved = found
        data["minimum"] = proof_record(framed, csv, csv_rows, edges, primary.edges,
                                       indices, solved, cards, PRIME)
    else:
        candidates = [
            {tuple(sorted((tuple(a), tuple(b)))) for _, _, a, b, _ in core["premises"]}
            for core in pattern_receipt["cores"]
        ]
        chosen = min(candidates, key=lambda group: (len(group), sorted(group)))
        edge_index = {pair: index for index, pair in enumerate(edges)}
        active = sorted(edge_index[pair] for pair in chosen)
        for i in active[:]:
            trial = [j for j in active if j != i]
            if collision([equations[j] for j in trial], PRIME):
                active = trial
        solved = collision([equations[j] for j in active], PRIME)
        data["upper_bound_proof"] = proof_record(framed, csv, csv_rows, edges, primary.edges,
                                                active, solved, cards, PRIME)
    return data


def run():
    start = process_time()
    previous = {suffix: json.loads((RESULTS / f"{CATALOGUE}{suffix}.json").read_text())
                for suffix in ("", "_short", "_intervals", "_patterns", "_integer", "_packing", "_connectivity")}
    remaining = math.floor(CATALOGUE_CPU - sum(item["cpu_seconds"] for item in previous.values()))
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = start + remaining - 30
    framed, csv = eye_inputs()
    _, _, _, patterns, _ = catalogue_inputs(framed, csv, CATALOGUE)
    data = {"scopes": {}}
    for scope in ("all", "anchor"):
        data["scopes"][scope] = run_scope(framed, csv, patterns, scope,
                                          previous["_patterns"]["scopes"][scope], deadline)
    data["cpu_seconds"] = process_time() - start
    save("january_link_minimum", data)
    print({key: value["checked_sizes"] for key, value in data["scopes"].items()}, data["cpu_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "january_50_5"))
    if parser.parse_args().stage == "controls":
        save("link_minimum_controls", controls())
    else:
        run()
