"""Exact rank-free opportunity certificates for the literal +1 clock and atlas cores."""

import json
from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random
from time import perf_counter

import audit
import clock
import screen

MOD = 83
BRANCH_CAP = 10_000


class Differences:
    def __init__(self, nodes, modulus):
        self.parent = {node: node for node in nodes}
        self.delta = dict.fromkeys(nodes, 0)
        self.modulus = modulus

    def root(self, node):
        if self.parent[node] != node:
            parent = self.parent[node]
            self.parent[node], offset = self.root(parent)
            self.delta[node] = (self.delta[node] + offset) % self.modulus
        return self.parent[node], self.delta[node]

    def bind(self, left, right, delta):
        lroot, lval = self.root(left)
        rroot, rval = self.root(right)
        target = (lval + delta - rval) % self.modulus
        if rroot == lroot:
            return target == 0
        self.parent[rroot] = lroot
        self.delta[rroot] = target
        return True


def components_bfs(nodes, edges, modulus):
    adjacency = defaultdict(list)
    for left, right, delta in edges:
        adjacency[left].append((right, delta))
        adjacency[right].append((left, -delta))
    groups, values = {}, {}
    for root in nodes:
        if root in groups:
            continue
        groups[root], values[root] = root, 0
        pending = [root]
        while pending:
            node = pending.pop()
            for other, delta in adjacency[node]:
                target = (values[node] + delta) % modulus
                if other in groups:
                    if values[other] != target:
                        return None
                    continue
                groups[other], values[other] = root, target
                pending.append(other)
    return {node: (groups[node], values[node]) for node in nodes}


def translate_for_inequalities(groups, forbidden, modulus, cap):
    order = sorted(groups, key=lambda group: (-sum(map(len, forbidden[group].values())), group))
    assigned = {}
    branches = 0
    capped = False

    def visit(i):
        nonlocal branches, capped
        if i == len(order):
            return True
        group = order[i]
        excluded = {(shift + diff) % modulus for older, shift in assigned.items() for diff in forbidden[older][group]}
        for step in ((0,) if i == 0 else range(modulus)):
            if step in excluded:
                continue
            if branches == cap:
                capped = True
                return False
            branches += 1
            assigned[group] = step
            if visit(i + 1):
                return True
            del assigned[group]
            if capped:
                return False
        return False

    solved = visit(0)
    return (assigned if solved else None), branches, capped


def solve(nodes, edges, unequal, modulus, cap):
    union = Differences(nodes, modulus)
    independent = components_bfs(nodes, edges, modulus)
    for left, right, delta in edges:
        if not union.bind(left, right, delta):
            assert independent is None
            return "inconsistent_cycle", None, 0
    assert independent is not None
    union_coords = {node: union.root(node) for node in nodes}
    for x, y in combinations(nodes, 2):
        (xr, xval), (yr, yval) = union_coords[x], union_coords[y]
        (xa, xother), (ya, yother) = independent[x], independent[y]
        assert (xr == yr) == (xa == ya)
        if xr == yr:
            assert (xval - yval - xother + yother) % modulus == 0

    forbidden = defaultdict(lambda: defaultdict(set))
    witness = None
    for x, dx, y, dy, reason in unequal:
        (xr, xval), (yr, yval) = union_coords[x], union_coords[y]
        difference = (xval + dx - yval - dy) % modulus
        if xr == yr and difference == 0:
            witness = reason
            break
        if xr != yr:
            forbidden[xr][yr].add(difference)
            forbidden[yr][xr].add(-difference % modulus)
    independent_clashes = []
    for x, dx, y, dy, reason in unequal:
        (xa, xother), (ya, yother) = independent[x], independent[y]
        if xa == ya and (xother + dx - yother - dy) % modulus == 0:
            independent_clashes.append(reason)
    if witness is not None:
        assert independent_clashes and independent_clashes[0] == witness
        return witness, None, 0
    assert not independent_clashes

    roots = {root for root, _ in union_coords.values()}
    shifts, branches, capped = translate_for_inequalities(roots, forbidden, modulus, cap)
    if shifts is None:
        return ("capped" if capped else "translation_unsat"), None, branches
    names = {node: (shifts[root] + value) % modulus for node, (root, value) in union_coords.items()}
    assert all((names[right] - names[left] - delta) % modulus == 0 for left, right, delta in edges)
    assert all((names[x] + dx - names[y] - dy) % modulus != 0 for x, dx, y, dy, _ in unequal)
    return "feasible", names, branches


def dry_oracle():
    rng = Random(221004903)
    counts = Counter()
    for modulus in (3, 5):
        nodes = tuple("ABCD")
        pairs = list(combinations(nodes, 2))
        for _ in range(128):
            edges = [(x, y, rng.randrange(modulus)) for x, y in rng.sample(pairs, rng.randrange(7))]
            unequal = [(x, rng.randrange(modulus), y, rng.randrange(modulus), "tiny_collision")
                       for x, y in rng.sample(pairs, rng.randrange(7))]
            status, _, _ = solve(nodes, edges, unequal, modulus, BRANCH_CAP)
            expected = False
            for values in product(range(modulus), repeat=len(nodes)):
                labels = dict(zip(nodes, values))
                if all((labels[y] - labels[x]) % modulus == offset for x, y, offset in edges) and all(
                    (labels[x] + dx) % modulus != (labels[y] + dy) % modulus for x, dx, y, dy, _ in unequal
                ):
                    expected = True
                    break
            assert (status == "feasible") == expected and status != "capped"
            counts[status] += 1
    return counts


def reconstruct(text, anchor, start, stop, raw, names):
    synthetic = [None] * len(raw)
    for t in range(start, stop):
        synthetic[t] = names["raw", raw[t]]
    for j, letter in enumerate(text.full, text.start):
        name = (names["letter", letter] + j) % MOD
        old = synthetic[anchor + j]
        assert old is None or old == name
        synthetic[anchor + j] = name
    for t, glyph in enumerate(synthetic):
        if glyph is None:
            left = synthetic[t - 1] if t else None
            right = synthetic[t + 1] if t + 1 < len(synthetic) else None
            synthetic[t] = next(g for g in (66, 0, 1, 2) if g != left and g != right)
    assert all(x != y for x, y in zip(synthetic, synthetic[1:]))
    assert audit.canonical(synthetic[start:stop]) == audit.canonical(raw[start:stop])
    letter_chart = {letter: names["letter", letter] for letter in set(text.full)}
    assert len(letter_chart) == len(set(letter_chart.values()))
    checks = Counter(core_cells=stop - start, excerpt_cells=len(text.full))
    physical = audit.plant_geometry({"X": synthetic})["X"]
    inverse = {glyph: letter for letter, glyph in letter_chart.items()}
    replayed = []
    for j, letter in enumerate(text.full, text.start):
        digits = physical[anchor + j + audit.TRIM][1]
        glyph = (digits[0] * 5 + digits[1]) * 5 + digits[2]
        replayed.append(inverse[(glyph - j) % MOD])
    assert "".join(replayed) == text.full
    return synthetic, letter_chart, checks


def leg_opportunity(text, anchor, start, stop, raw):
    if not clock.in_bounds(text, anchor, raw):
        return {"status": "out_of_bounds"}, None, Counter()
    raw_nodes = [("raw", value) for value in sorted(set(raw[start:stop]))]
    letter_nodes = [("letter", letter) for letter in sorted(set(text.full))]
    edges = []
    emit = {t: (("raw", raw[t]), 0) for t in range(start, stop)}
    for j, letter in enumerate(text.full, text.start):
        t = anchor + j
        vertex = ("letter", letter)
        if t in emit:
            edges.append((vertex, ("raw", raw[t]), j))
        else:
            emit[t] = (vertex, j)
    unequal = [(left, 0, right, 0, reason) for nodes, reason in ((raw_nodes, "raw_collision"),
                                                                (letter_nodes, "letter_collision"))
               for left, right in combinations(nodes, 2)]
    begin, end = min(emit), max(emit)
    unequal.extend((*emit[t], *emit[t + 1], "double_collision") for t in range(begin, end))
    status, names, branches = solve(raw_nodes + letter_nodes, edges, unequal, MOD, BRANCH_CAP)
    receipt = {"status": status, "branches": branches}
    if names is None:
        return receipt, None, Counter()
    synthetic, chart, checks = reconstruct(text, anchor, start, stop, raw, names)
    receipt["chart"] = chart
    receipt["core"] = synthetic[start:stop]
    return receipt, synthetic, checks


def main():
    started = perf_counter()
    oracle = dry_oracle()
    rows, bodies, _ = audit.load_frames()
    source, _ = screen.load_sources({})
    words = audit.source_words(audit.load_json(audit.OUT / "primary.json"))
    result = {"tiny_exhaustive": oracle, "arms": {}}
    for wide in (False, True):
        cases = []
        leg_status, outcomes, checks = Counter(), Counter(), Counter()
        for site in clock.atlas_sites(rows, wide):
            site_outputs = []
            for (panel, t), (core_panel, start, stop) in zip(site.legs, rows[site.identifier]):
                assert panel == core_panel
                versions = {}
                for version, text in source.items():
                    evidence, carrier, comparisons = leg_opportunity(text, t, start, stop, bodies[panel])
                    versions[version] = (evidence, carrier)
                    leg_status[evidence["status"]] += 1
                    checks.update(comparisons)
                site_outputs.append(versions)
            left, right = site_outputs
            pair_results = {}
            for order in screen.ORDERS:
                carrier = {panel: bank[version][1] for (panel, _), bank, version in zip(site.legs, site_outputs, order)}
                statuses = [bank[version][0]["status"] for bank, version in zip(site_outputs, order)]
                if set(statuses) == {"feasible"}:
                    lookup = screen.assess(source, site, carrier, 1)[2]
                    grades, _, _ = audit.evaluate(words, site.legs, carrier, 1)
                    assert grades == lookup and grades[order]["exact"]
                    if order in ("AB", "BA") and grades[order]["qualified"]:
                        pair_results[order] = "qualifies"
                    else:
                        pair_results[order] = "exact_only"
                    checks["paired_carriers"] += 1
                elif all(x in ("feasible", "capped") for x in statuses):
                    pair_results[order] = "unknown"
                else:
                    pair_results[order] = "impossible"
                outcomes[f"{order}_{pair_results[order]}"] += 1
            cases.append({"site": [site.identifier, site.offset], "pairs": pair_results,
                          "legs": [{v: {k: item for k, item in evidence.items() if k != "chart"}
                                    for v, (evidence, _) in leg.items()} for leg in (left, right)]})
        result["arms"]["expanded" if wide else "original"] = {
            "leg_status": leg_status, "pair_status": outcomes, "replayed": checks, "details": cases,
        }
    result["seconds"] = perf_counter() - started
    (audit.OUT / "geometry.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({arm: {k: v for k, v in values.items() if k != "details"}
                      for arm, values in result["arms"].items()}, indent=2))


if __name__ == "__main__":
    main()
