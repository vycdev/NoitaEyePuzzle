"""Equality obstructions for a fixed crib on an arbitrarily ordered F83 wheel.

Only homogeneous row identities and forbidden equalities are tested. This
script never constructs a chart or step map for the target observations.
"""

import argparse
import json
import random
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path
from time import perf_counter

import wheel
from replay import OUT, P, PANELS, STARTS, physical_bodies


MODES = ("any_nonzero_steps", "distinct_nonzero_steps")


def add_scaled(left, right, coefficient, prime):
    for column, value in right.items():
        value = (left.get(column, 0) + coefficient * value) % prime
        if value:
            left[column] = value
        else:
            left.pop(column, None)


def equality(positive, negative=None):
    result = {positive: 1}
    if negative is not None:
        assert negative != positive
        result[negative] = -1
    return result


def transition(previous, current, token, prime):
    assert previous != current
    return {current: 1, previous: -1, prime + token: -1}


def signature(row, prime):
    if not row:
        return ()
    inverse = pow(row[min(row)] % prime, -1, prime)
    return tuple((column, inverse * row[column] % prime) for column in sorted(row))


class RowSpace:
    def __init__(self, equations, prime):
        self.prime = prime
        self.pivots = {}
        for equation in equations:
            reduced = self.project(equation)
            if reduced:
                normalized = dict(signature(reduced, prime))
                self.pivots[min(normalized)] = normalized

    def project(self, equation):
        reduced = {j: v % self.prime for j, v in equation.items() if v % self.prime}
        for pivot, row in sorted(self.pivots.items()):
            if pivot in reduced:
                add_scaled(reduced, row, -reduced[pivot], self.prime)
        return reduced


class PrefixVerifier:
    """Independent elimination via highest pivots on cumulative E1 equations."""

    def __init__(self, equations, prime):
        self.prime = prime
        self.equations = []
        self.pivots = {}
        for row in equations:
            self.append(row)

    def resolve(self, equation):
        residual = {j: v % self.prime for j, v in equation.items() if v % self.prime}
        weights = {}
        for pivot in sorted(self.pivots, reverse=True):
            if pivot in residual:
                row, combination = self.pivots[pivot]
                factor = residual[pivot]
                add_scaled(residual, row, -factor, self.prime)
                add_scaled(weights, combination, factor, self.prime)
        return residual, weights

    def append(self, equation):
        index = len(self.equations)
        self.equations.append(equation)
        residual, inferred = self.resolve(equation)
        if residual:
            pivot = max(residual)
            inverse = pow(residual[pivot], self.prime - 2, self.prime)
            form = {j: v * inverse % self.prime for j, v in residual.items()}
            weights = {j: -v * inverse % self.prime for j, v in inferred.items()}
            weights[index] = inverse
            self.pivots[pivot] = form, weights

    def witness(self, target, added):
        rebuilt = PrefixVerifier([], self.prime)
        rebuilt.equations = self.equations.copy()
        rebuilt.pivots = self.pivots.copy()
        for equation in added:
            rebuilt.append(equation)
        residual, weights = rebuilt.resolve(target)
        assert not residual
        total = {}
        for index, coefficient in weights.items():
            add_scaled(total, rebuilt.equations[index], coefficient, self.prime)
        assert total == {j: v % self.prime for j, v in target.items()}
        return sorted(weights.items())


def literal_pattern(text):
    seen = {}
    return tuple(seen.setdefault(ch, len(seen)) for ch in text)


def prefix_rows(wire, start, tokens, prime):
    result = []
    previous = wire[start - 1]
    counts = Counter()
    for k, token in enumerate(tokens):
        current = wire[start + k]
        counts[prime + token] -= 1
        row = dict(counts)
        if current != previous:
            row[current] = 1
            row[previous] = -1
        result.append(row)
    return result


def forbidden_relations(labels, used, prime, distinct):
    for a, b in combinations(labels, 2):
        yield "glyph_collision", equality(a, b)
    for token in used:
        yield "zero_step", equality(prime + token)
    if distinct:
        for a, b in combinations(used, 2):
            yield "step_collision", equality(prime + a, prime + b)


def forbidden_index(space, relations):
    result = {}
    for kind, relation in relations:
        key = signature(space.project(relation), space.prime)
        result.setdefault(key, (kind, relation))
    return result


def forced_by_pair(first, second, forbidden, prime):
    if not first or not second or first == second:
        return None
    left = dict(first)
    right = dict(second)
    # First and second are individually allowed. Check the other p-1 lines.
    for multiple in range(1, prime):
        combined = left.copy()
        add_scaled(combined, right, multiple, prime)
        target = forbidden.get(signature(combined, prime))
        if target is not None:
            return target
    return None


def clique_cover(vertices, conflicts):
    if not vertices:
        return []
    ordered = sorted(vertices, key=lambda v: (-sum(tuple(sorted((u, v))) in conflicts for u in vertices), v))
    candidates = []
    for order in (sorted(vertices), ordered):
        cliques = []
        for vertex in order:
            group = next((members for members in cliques
                          if all(tuple(sorted((u, vertex))) in conflicts for u in members)), None)
            if group is None:
                cliques.append([vertex])
            else:
                group.append(vertex)
        candidates.append(cliques)
    return min(candidates, key=len)


class Audit:
    def __init__(self):
        self.counts = Counter()
        self.examples = {}

    def verify(self, context, verifier, target, added, positions):
        kind, relation = target
        mode, aliases, start, panel = context
        weights = verifier.witness(relation, added)
        stage = ("E1", "single", "pair")[len(added)]
        label = f"{mode}/{stage}/{kind}"
        self.counts[label] += 1
        if label not in self.examples:
            self.examples[label] = {"literals": aliases, "body_start": start, "panel": panel,
                                    "added_body_indices": [start + k for k in positions],
                                    "target_variable_coefficients": sorted(relation.items()),
                                    "prefix_then_added_equation_weights": weights}


def panel_ceiling(projected, equations, forbidden, context, verifier, audit, threshold):
    rejected = {k: forbidden[row] for k, row in enumerate(projected) if row and row in forbidden}
    for k, target in rejected.items():
        audit.verify(context, verifier, target, [equations[k]], [k])
    survivors = [k for k in range(len(equations)) if k not in rejected]
    if len(survivors) < threshold:
        return {"ceiling": len(survivors), "single_blockers": sorted(rejected), "pairs_checked": 0, "cliques": []}
    conflicts = {}
    for i, j in combinations(survivors, 2):
        failure = forced_by_pair(projected[i], projected[j], forbidden, P)
        if failure is not None:
            conflicts[i, j] = failure
    cliques = clique_cover(survivors, conflicts)
    assert sorted(k for clique in cliques for k in clique) == survivors
    for clique in cliques:
        for i, j in combinations(sorted(clique), 2):
            audit.verify(context, verifier, conflicts[i, j], [equations[i], equations[j]], [i, j])
    return {"ceiling": len(cliques), "single_blockers": sorted(rejected),
            "pairs_checked": len(survivors) * (len(survivors) - 1) // 2, "pair_conflicts": len(conflicts),
            "cliques": cliques}


def placement(bodies, start, tokens, aliases, audit, threshold=12):
    labels = sorted({v for panel in PANELS for v in bodies[panel][start - 1:start + len(tokens)]})
    used = sorted(set(tokens))
    equations = {panel: [transition(bodies[panel][start + i - 1], bodies[panel][start + i], ch, P)
                         for i, ch in enumerate(tokens)] for panel in PANELS}
    space = RowSpace(equations["east1"], P)
    prefixes = prefix_rows(bodies["east1"], start, tokens, P)
    for i, prefix in enumerate(prefixes):
        duplicate = {}
        add_scaled(duplicate, prefix, 1, P)
        if i:
            add_scaled(duplicate, prefixes[i - 1], -1, P)
        assert duplicate == {j: v % P for j, v in equations["east1"][i].items()}
    verifier = PrefixVerifier(prefixes, P)
    assert len(verifier.pivots) == len(space.pivots)
    projected = {panel: [signature(space.project(eq), P) for eq in equations[panel]] for panel in PANELS[1:]}
    settings = {}
    for mode in MODES:
        forbidden = forbidden_index(space, forbidden_relations(labels, used, P, mode == MODES[1]))
        if () in forbidden:
            target = forbidden[()]
            audit.verify((mode, aliases, start, "east1"), verifier, target, [], [])
            settings[mode] = {"e1_obstruction": target[0], "transfer_unresolved": False}
            continue
        ceilings = {panel: panel_ceiling(projected[panel], equations[panel], forbidden,
                                         (mode, aliases, start, panel), verifier, audit, threshold)
                    for panel in PANELS[1:]}
        settings[mode] = {"e1_obstruction": None, "panels": ceilings,
                          "transfer_unresolved": sum(v["ceiling"] >= threshold for v in ceilings.values()) >= 2}
    return settings


def tiny_controls():
    checked = Counter()
    missed = Counter()
    for prime in (3, 5):
        ranks = [tuple([0, *tail]) for tail in permutations(range(1, prime))]
        for length in (1, 2, 3):
            for tail in product(range(prime), repeat=length):
                wire = (0, *tail)
                if any(u == v for u, v in zip(wire, tail)):
                    continue
                for source in product(range(min(3, prime - 1)), repeat=length):
                    used = sorted(set(source))
                    local = [transition(u, v, token, prime) for u, v, token in zip(wire, tail, source)]
                    space = RowSpace(local, prime)
                    oracle = PrefixVerifier(prefix_rows(wire, 1, source, prime), prime)
                    possible = [False, False]
                    for chart in ranks:
                        steps = defaultdict(set)
                        for u, v, token in zip(wire, tail, source):
                            steps[token].add((chart[v] - chart[u]) % prime)
                        if all(len(st) == 1 for st in steps.values()):
                            possible[0] = True
                            possible[1] |= len(set(map(frozenset, steps.values()))) == len(steps)
                    for i, mode in enumerate(MODES):
                        checked[f"F{prime}/{mode}"] += 1
                        forbidden = forbidden_index(space, forbidden_relations(sorted(set(wire)), used, prime, bool(i)))
                        if () in forbidden:
                            assert not possible[i], (prime, wire, source)
                            oracle.witness(forbidden[()][1], [])
                        elif not possible[i]:
                            missed[f"F{prime}/{mode}"] += 1
    return {"checked": checked, "infeasible_without_equality_certificate": missed}


def relabeled_controls():
    sources, by_source, _ = wheel.source_menu()
    source_text = {v["id"]: v["text"] for v in sources}
    rng = random.Random(4201204)
    audit = Audit()
    records = []
    for case, trial, positive, decoy in wheel.control_packets(sources, by_source):
        chart = [v for v in range(P) if v != 66]
        rng.shuffle(chart)
        chart.insert(66, 66)
        inverse = {v: i for i, v in enumerate(chart)}
        mapped = [{panel: [chart[x] for x in wire] for panel, wire in packet.items()}
                  for packet in (positive, decoy)]
        crib = trial.crib
        start = case["start"]
        a, b = case["key"]
        for panel in ("east1", *case["supporting_panels"]):
            mapped_wire = mapped[0][panel]
            increment_total = 0
            base = inverse[mapped_wire[start - 1]]
            for i, p in enumerate(trial.ranks):
                increment_total += a * p + b
                assert (inverse[mapped_wire[start + i]] - base - increment_total) % P == 0
        tokens = literal_pattern(source_text[crib])
        good = placement(mapped[0], start, tokens, [crib], audit)
        bad = placement(mapped[1], start, tokens, [crib], audit)
        good_unresolved = [good[mode]["transfer_unresolved"] for mode in MODES]
        bad_unresolved = [bad[mode]["transfer_unresolved"] for mode in MODES]
        assert all(good_unresolved), (crib, start)
        records.append({**case, "positive_survives": good_unresolved, "decoy_survives": bad_unresolved})
    assert len(records) == 24
    return {"pairs": records, "verified_certificates": audit.counts, "positives_survive": [24, 24],
            "decoys_survive": [sum(v["decoy_survives"][i] for v in records) for i in range(len(MODES))]}


def targeted_controls():
    # Same origin and source token at the first and third events force the two
    # distinct following glyphs to coincide; none of the observed edges doubles.
    example = [0, 1, 0, 2] + [1, 0] * 16
    audit = Audit()
    bodies = {panel: example for panel in PANELS}
    analytic = placement(bodies, 1, (0, 1, 0), ["adversarial"], audit, threshold=3)
    assert all(analytic[mode]["e1_obstruction"] == "glyph_collision" for mode in MODES)
    return audit.examples


def run_controls():
    begun = perf_counter()
    tiny = tiny_controls()
    targeted = targeted_controls()
    supplied = relabeled_controls()
    return {"modes": MODES, "tiny": tiny, "adversarial": targeted, "supplied": supplied,
            "script_sha256": wheel.sha256(Path(__file__)), "seconds": perf_counter() - begun}


def run_eye():
    begun = perf_counter()
    control = wheel.load_json(OUT / "chart_controls.json")
    assert control["script_sha256"] == wheel.sha256(Path(__file__))
    assert control["supplied"]["positives_survive"] == [24, 24]
    bodies, _ = physical_bodies()
    sources, _, _ = wheel.source_menu()
    patterns = defaultdict(list)
    for source in sources:
        patterns[literal_pattern(source["text"])].append(source["id"])
    audit = Audit()
    rows = []
    counts = {mode: Counter() for mode in MODES}
    for pattern, aliases in patterns.items():
        for start in STARTS:
            trial = placement(bodies, start, pattern, aliases, audit)
            for mode, value in trial.items():
                if value["e1_obstruction"]:
                    counts[mode]["e1:" + value["e1_obstruction"]] += 1
                elif not value["transfer_unresolved"]:
                    counts[mode]["transfer_rejected"] += 1
                else:
                    counts[mode]["unresolved"] += 1
            rows.append({"start": start, "length": len(pattern), "literals": aliases, "modes": trial})
    return {"rows": rows, "literal_patterns": len(patterns), "full_menu_counts": counts,
            "verified_certificates": audit.counts, "witness_examples": audit.examples,
            "seconds": perf_counter() - begun}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    if args.stage == "controls":
        result = run_controls()
        wheel.save_json(OUT / "chart_controls.json", result)
        print(json.dumps({"tiny": result["tiny"], "survival": [result["supplied"]["positives_survive"],
                                                               result["supplied"]["decoys_survive"]],
                          "seconds": result["seconds"]}))
    else:
        result = run_eye()
        wheel.save_json(OUT / "chart_eye.json", result)
        print(json.dumps({key: value for key, value in result.items() if key not in ("rows", "witness_examples")}))


if __name__ == "__main__":
    main()
