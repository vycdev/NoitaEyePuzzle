"""Certify how many whole catalogue patterns must be removed under commutation."""

import argparse
import json
import math
import resource
from collections import Counter, defaultdict
from itertools import combinations, product
from time import process_time

from commute_linear import (
    BudgetReached, Echelon, add_scaled, checkpoint, evaluate, find_injective, gauged_forms,
    independent_collisions, independent_exhaustion, independent_prefix_replay, prefix_system,
    replay_deck, scalar_witness,
)
from run_commute import (
    CATALOGUE_CPU, PRIME, RECIPES, RESULTS, TARGET, catalogue_inputs, eye_inputs, save,
)
from graph import action_words, build_graph, replay_incidence


def included(mask, size):
    return tuple(i for i in range(size) if mask & (1 << i))


class PatternMenu:
    def __init__(self, rows, columns, prime):
        self.cards = sorted(set().union(*rows))
        self.index = {card: i for i, card in enumerate(self.cards, 1)}
        self.rows = rows
        self.prime = prime
        self.equations = []
        self.columns = columns
        self.cache = {}

        def displacement(cell):
            panel, t = cell
            assert t >= 1
            before = self.index[rows[panel][t - 2]] if t > 1 else 0
            after = self.index[rows[panel][t - 1]]
            return {} if before == after else {before: prime - 1, after: 1}

        for i, pattern in enumerate(columns):
            equations = []
            for offset, cells in pattern:
                root, *others = cells
                first = displacement(root) if others else {}
                for other in others:
                    diff = first.copy()
                    add_scaled(diff, displacement(other), -1, prime)
                    if diff:
                        equations.append(((i, offset, root, other), diff))
            self.equations.append(equations)

    def linear(self, mask, proof=False):
        system = Echelon(self.prime)
        for i in included(mask, len(self.columns)):
            for ref, row in self.equations[i]:
                system.insert(row.copy(), ref if proof else None)
        return system

    def collision(self, mask):
        if mask not in self.cache:
            system = self.linear(mask)
            known = {}
            for card, col in self.index.items():
                residual, _ = system.reduce({col: 1})
                previous = known.setdefault(tuple(sorted(residual.items())), card)
                if previous != card:
                    self.cache[mask] = (previous, card)
                    break
            else:
                self.cache[mask] = None
        return self.cache[mask]

    def certificate(self, mask):
        first, second = self.collision(mask)
        system = self.linear(mask, proof=True)
        residual, proof = system.reduce({self.index[first]: 1, self.index[second]: self.prime - 1})
        assert not residual
        terms = Counter()
        premises = []
        for (i, offset, a, b), weight in sorted(proof.items()):
            premises.append([i, offset, a, b, weight])
            for (p, t), signed in ((a, weight), (b, -weight)):
                terms[p, t] += signed
                if t > 1:
                    terms[p, t - 1] -= signed
        original = [[p, t, w % self.prime] for (p, t), w in sorted(terms.items()) if w % self.prime]
        return {"cards": [first, second], "terms": original, "premises": premises}


def complete_coverage(size, maximum, cores, deadline):
    """Verify coverage independently by visiting every mask in integer order."""
    counts = bytearray(1 << size)
    larger = Counter()
    for mask in range(1, len(counts)):
        if mask % 256 == 0:
            checkpoint(deadline)
        counts[mask] = counts[mask >> 1] + (mask & 1)
        if counts[mask] > maximum:
            assert any(mask & core == core for core in cores)
            larger[counts[mask]] += 1
    assert dict(larger) == {k: math.comb(size, k) for k in range(maximum + 1, size + 1)}
    return larger


def search(menu, certify, confirm_clear, deadline=float("inf")):
    size = len(menu.columns)
    cores = {}
    pruned = 0

    def add_core(mask):
        for i in included(mask, size):
            omit = mask ^ (1 << i)
            if menu.collision(omit):
                mask = omit
        assert mask and all(menu.collision(mask ^ (1 << i)) is None for i in included(mask, size))
        if mask not in cores:
            cores[mask] = certify(mask, menu.certificate(mask))

    for i in range(size):
        if menu.collision(1 << i):
            add_core(1 << i)
    survivors = tuple(i for i in range(size) if 1 << i not in cores)
    for cardinality in range(len(survivors), -1, -1):
        maxima = []
        for indices in combinations(survivors, cardinality):
            checkpoint(deadline)
            mask = sum(1 << i for i in indices)
            if any(mask & core == core for core in cores):
                pruned += 1
            elif menu.collision(mask):
                add_core(mask)
            else:
                confirm_clear(mask)
                maxima.append(mask)
        if maxima:
            coverage = complete_coverage(size, cardinality, cores, deadline)
            return {
                "pattern_count": size, "subset_menu": 1 << size,
                "collision_free_maximum": cardinality,
                "collision_free_maxima": [included(mask, size) for mask in maxima],
                "subsets_checked_by_elimination": len(menu.cache),
                "search_pruned_by_known_core": pruned, "certified_larger_masks_by_size": coverage,
                "cores": [{"patterns": included(mask, size), **certificate}
                          for mask, certificate in sorted(cores.items())],
            }, maxima
    raise AssertionError("an empty pattern subset must be collision-free")


def toy_words(rows, columns, mask):
    cells = {(p, t) for p, row in enumerate(rows) for t in range(1, len(row) + 1)}
    connected = {cell: {cell} for cell in cells}
    for i in included(mask, len(columns)):
        for _, classmates in columns[i]:
            union = set().union(*(connected[cell] for cell in classmates))
            for cell in union:
                connected[cell] = union
    return tuple(tuple(min(connected[p, t]) for t in range(1, len(row) + 1))
                 for p, row in enumerate(rows))


def controls():
    rows = ((0, 1, 2, 0, 3, 4), (1, 0, 4))
    columns = (
        ((0, ((0, 2), (0, 3))),), ((0, ((0, 3), (0, 4))),),
        ((0, ((0, 2), (0, 3))),), ((0, ((0, 2), (1, 2))),),
    )
    menu = PatternMenu(rows, columns, 5)
    physical_best, collision_free_best = 0, 0
    brute_results = {}
    for mask in range(1 << len(columns)):
        words = toy_words(rows, columns, mask)
        forced = {(a, b) for a, b in combinations(range(5), 2)}
        physical = False
        for start, *coordinates in product(range(5), repeat=6):
            shifts = {}
            consistent = True
            for word, row in zip(words, rows):
                last = start
                for action, glyph in zip(word, row):
                    now = coordinates[glyph]
                    shift = (now - last) % 5
                    consistent = shifts.setdefault(action, shift) == shift
                    if not consistent:
                        break
                    last = now
                if not consistent:
                    break
            if consistent:
                forced = {(a, b) for a, b in forced if coordinates[a] == coordinates[b]}
                physical |= len(set(coordinates)) == 5
        assert bool(menu.collision(mask)) == bool(forced)
        count = len(included(mask, len(columns)))
        if not forced:
            collision_free_best = max(collision_free_best, count)
        if physical:
            physical_best = max(physical_best, count)
        brute_results[mask] = {"forced_pairs": len(forced), "physical": physical}

    def verify(mask, certificate):
        independent_prefix_replay([certificate], toy_words(rows, columns, mask), rows, 5)
        return certificate

    def confirm(mask):
        assert not brute_results[mask]["forced_pairs"]

    result, maxima = search(PatternMenu(rows, columns, 5), verify, confirm)
    assert result["collision_free_maximum"] == collision_free_best == physical_best == 2
    assert maxima == [0b0101]
    return {"search": result, "independent_exact": brute_results, "assignments_per_mask": 5 ** 6}


def run_scope(framed, csv, patterns, scope, deadline):
    rows = tuple(row[1:] for row in framed)
    other_rows = tuple(row[1:] for row in csv)
    key_to_index = {p.signature: i for i, p in enumerate(patterns)}
    full_incidence = replay_incidence(csv, patterns, scope, TARGET, False)
    full_graph = build_graph(framed, patterns, scope, TARGET, False)
    assert full_graph.labels == full_incidence.labels
    assert all(origins == full_incidence.origins(*pair) for pair, origins in full_graph.edges.items())
    columns = defaultdict(list)
    for (signature, offset), cells in sorted(full_incidence.columns.items()):
        if len(cells) >= 2:
            assert all(t > 0 for _, t in cells)
            columns[key_to_index[signature]].append((offset, sorted(cells)))
    menu = PatternMenu(rows, [columns[i] for i in range(len(patterns))], PRIME)

    def rebuild(mask):
        selected = tuple(patterns[i] for i in included(mask, len(patterns)))
        graph = build_graph(framed, selected, scope, TARGET, False)
        incidence = replay_incidence(csv, selected, scope, TARGET, False)
        assert graph.labels == incidence.labels and graph.components[TARGET] == (TARGET,)
        return incidence, action_words(csv, incidence.labels)

    def certify(mask, certificate):
        incidence, words = rebuild(mask)
        for i, offset, a, b, _ in certificate["premises"]:
            assert mask & (1 << i) and (patterns[i].signature, offset) in incidence.origins(a, b)
        terms = independent_prefix_replay([certificate], words, other_rows, PRIME)
        return {**certificate, "checked_terms": terms, "operation_classes": len(set().union(*words))}

    def confirm_clear(mask):
        _, words = rebuild(mask)
        pairs, _ = independent_collisions(words, other_rows, menu.cards, PRIME)
        assert not pairs

    result, masks = search(menu, certify, confirm_clear, deadline)
    result["patterns"] = [{"signature": p.signature, "starts": p.starts} for p in patterns]
    attempts = result["completion_attempts"] = []
    for mask in masks[:3]:
        begin = process_time()
        stop = min(deadline, begin + 20)
        attempt = {"patterns": included(mask, len(patterns)), "status": "UNKNOWN"}
        try:
            _, words = rebuild(mask)
            system, cards, _ = prefix_system(words, other_rows, PRIME, stop)
            forms = gauged_forms(system, PRIME)
            params, nodes = find_injective(forms, PRIME, stop)
            attempt["nodes"] = nodes
            if params is not None:
                values = scalar_witness(evaluate(forms, params, PRIME), cards, words, other_rows, PRIME)
                attempt.update({"status": "FEASIBLE", "witness": values,
                                "replay": replay_deck(values, words, rows, PRIME)})
            else:
                excluded, covered = independent_exhaustion(words, rows, cards, PRIME, stop)
                assert excluded
                attempt.update({"status": "EXHAUSTED", "independent_assignments": covered})
        except BudgetReached:
            attempt["capped"] = True
        attempt["cpu_seconds"] = process_time() - begin
        attempts.append(attempt)
        if attempt["status"] == "FEASIBLE":
            result["maximum_commuting_feasible"] = len(attempt["patterns"])
            break
    _, private_words = rebuild(0)
    empty_values = scalar_witness([0, *range(PRIME)], menu.cards, private_words, rows, PRIME)
    result["empty_scope_replay"] = replay_deck(empty_values, private_words, other_rows, PRIME)
    return result


def run_catalogue(catalogue):
    start = process_time()
    previous_cpu = sum(json.loads((RESULTS / f"{catalogue}{suffix}.json").read_text())["cpu_seconds"]
                       for suffix in ("", "_short", "_intervals"))
    remaining = math.floor(CATALOGUE_CPU - previous_cpu)
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = start + remaining - 30
    data = {"catalogue": catalogue, "capped": False, "scopes": {}}
    try:
        framed, csv = eye_inputs()
        _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
        for scope in ("all", "anchor"):
            data["scopes"][scope] = run_scope(framed, csv, patterns, scope, deadline)
    except BudgetReached:
        data["capped"] = True
    data["cpu_seconds"] = process_time() - start
    save(f"{catalogue}_patterns", data)
    print(catalogue, {key: (val["collision_free_maximum"], val.get("maximum_commuting_feasible"))
                      for key, val in data["scopes"].items()}, data["cpu_seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    stage = parser.parse_args().stage
    if stage == "controls":
        save("pattern_controls", controls())
    else:
        run_catalogue(stage)
