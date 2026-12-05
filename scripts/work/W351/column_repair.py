"""Find and independently certify the minimum nonanchor column deletions."""

import argparse
from collections import Counter, defaultdict, deque
from itertools import combinations, permutations
import json
import resource
from time import process_time

from screen import RECIPES, RESULTS, TARGET, build_graph, catalogue, eye_inputs
from screen import independent_catalogue, replay_incidence, save
from split_start import (
    BudgetReached, build_integers, checkpoint, original_terms, replay_certificate, transitions,
)
from tagged_decks import decide_tagged, tagged_data, verify_physical


class Columns:
    def __init__(self, rows, columns, anchors):
        self.rows = rows
        self.columns = columns
        self.anchors = set(anchors)
        self.body = tuple(tuple((p, t) for t in range(1, len(row) + 1))
                          for p, row in enumerate(rows))
        cells = set().union(*columns.values(), *self.body)
        self.index = {cell: i for i, cell in enumerate(sorted(cells))}
        self.removable = set(columns) - self.anchors
        self.members = defaultdict(list)
        for col, column in sorted(columns.items()):
            for cell in column:
                self.members[cell].append(col)
        _, self.cards = tagged_data(rows)

    def partition(self, kept):
        parent = list(range(len(self.index)))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for col in sorted(kept):
            first, *rest = self.columns[col]
            for cell in rest:
                a, b = sorted((root(self.index[first]), root(self.index[cell])))
                parent[b] = a
        return tuple(tuple(root(self.index[cell]) for cell in row) for row in self.body)

    def dependencies(self, proof, words, kept):
        groups = defaultdict(list)
        weights = defaultdict(dict)
        for p, t, n in proof["terms"]:
            weights[p][t] = n
        for p, ledger in weights.items():
            carry = 0
            for t in range(max(ledger), 0, -1):
                carry += ledger.get(t, 0)
                if carry:
                    groups[words[p][t - 1]].append((p, t))

        used = set()
        for cells in groups.values():
            start, *rest = sorted(cells)
            left = set(rest)
            visited_columns = set()
            parent = {start: None}
            queue = deque([start])
            while left and queue:
                current = queue.popleft()
                for col in self.members[current]:
                    if col in visited_columns or col not in kept:
                        continue
                    visited_columns.add(col)
                    for other in self.columns[col]:
                        if other not in parent:
                            parent[other] = current, col
                            queue.append(other)
                            left.discard(other)
            assert not left
            for cell in rest:
                while cell != start:
                    cell, col = parent[cell]
                    used.add(col)
        return sorted(used - self.anchors)


def first_collision(menu, words, deadline):
    rows, cards = menu.rows, menu.cards
    generators, refs = transitions(words, rows, cards, retag=True)
    basis = build_integers(generators, deadline)
    pivots = sorted(basis.basis.items(), reverse=True)
    forms = defaultdict(dict)
    for i, card in enumerate(cards, 1):
        checkpoint(deadline)
        residual = {i: 1}
        for pivot, (row, _) in pivots:
            coefficient = residual.get(pivot, 0)
            if coefficient:
                quotient = coefficient // row[pivot]
                if not quotient:
                    continue
                for j, v in row.items():
                    value = residual.get(j, 0) - quotient * v
                    if value:
                        residual[j] = value
                    else:
                        residual.pop(j, None)
        form = tuple(sorted(residual.items()))
        p = card[0]
        if form in forms[p]:
            j = forms[p][form]
            valid, lineage = basis.reduce({j: 1, i: -1}, with_proof=True)
            assert valid
            return {"cards": [cards[j - 1], card], "terms": original_terms(lineage, refs, None)}
        forms[p][form] = i
    return None


def search(menu, independent, oracle, deadline, maximum_depth=5, maximum_nodes=2048):
    states = {}
    result = {"certified_lower_bound": 0, "depths": [], "capped": False}

    def visit(removed, depth):
        checkpoint(deadline)
        if removed not in states:
            if len(states) >= maximum_nodes:
                raise BudgetReached
            kept = menu.anchors | (menu.removable - set(removed))
            words = menu.partition(kept)
            proof = first_collision(menu, words, deadline)
            if proof is not None:
                support = menu.dependencies(proof, words, kept)
                minimal_words, _ = independent(menu.anchors | set(support))
                replay_certificate(proof, minimal_words, menu.rows, None, retag=True)
                entry = {"deletions": removed, "support": support, "proof": proof}
            else:
                other, links = independent(kept)
                assert words == other
                solution = oracle(words, other, min(deadline, process_time() + 5))
                entry = {"deletions": removed, "replayed_links": links, **solution}
            states[removed] = entry
        entry = states[removed]
        if entry.get("witness"):
            result["selected"] = entry
            return "FEASIBLE"
        if "proof" not in entry:
            return "UNKNOWN"
        if len(removed) == depth:
            return "EXCLUDED"
        verdict = "EXCLUDED"
        for col in entry["support"]:
            status = visit(tuple(sorted((*removed, col))), depth)
            if status == "FEASIBLE":
                return status
            if status == "UNKNOWN":
                verdict = "UNKNOWN"
        return verdict

    try:
        for depth in range(maximum_depth + 1):
            status = visit((), depth)
            result["depths"].append([depth, status])
            if status == "FEASIBLE":
                break
            if status == "EXCLUDED":
                result["certified_lower_bound"] = depth + 1
    except BudgetReached:
        result["capped"] = True
    result["states"] = list(states.values())
    return result


def verify_coverage(data, menu, independent, deadline=float("inf")):
    states = {}
    proof_terms = 0
    for entry in data["states"]:
        checkpoint(deadline)
        removed = frozenset(entry["deletions"])
        assert removed <= menu.removable and removed not in states
        states[removed] = entry
        if "proof" in entry:
            support = set(entry["support"])
            assert support <= menu.removable - removed
            words, _ = independent(menu.anchors | support)
            proof_terms += replay_certificate(entry["proof"], words, menu.rows, None, retag=True)

    def cover(removed, left, seen):
        if removed in seen:
            return
        entry = states[removed]
        assert "proof" in entry
        if left:
            for column in entry["support"]:
                cover(removed | {column}, left - 1, seen)
        seen.add(removed)

    for depth, status in data["depths"]:
        if status == "EXCLUDED":
            cover(frozenset(), depth, set())
    return {"checked_proofs": sum("proof" in e for e in states.values()),
            "checked_original_terms": proof_terms}


def exact_control(duplicate):
    rows = ((0, 1, 0, 2, 0, 3, 0, 4),)
    definitions = {0: ((0, 2), (0, 4)), 1: ((0, 6), (0, 8))}
    if duplicate:
        definitions[2] = definitions[0]
    menu = Columns(rows, definitions, ())

    def literal(kept):
        # Apply the column equalities by repeated literal class replacement.
        groups = {cell: index for cell, index in menu.index.items()}
        for column in kept:
            a, b = definitions[column]
            root, lose = sorted((groups[a], groups[b]))
            groups = {cell: root if label == lose else label for cell, label in groups.items()}
        return tuple(tuple(groups[cell] for cell in row) for row in menu.body), len(kept)

    def oracle(words, other, deadline):
        assert words == other
        for coordinates in permutations(range(5)):
            displacements = {}
            w, row = words[0], rows[0]
            for t in range(1, len(row)):
                delta = (coordinates[row[t]] - coordinates[row[t - 1]]) % 5
                if displacements.setdefault(w[t], delta) != delta:
                    break
            else:
                return {"witness": coordinates}
        return {}

    possible = []
    for count in range(len(definitions) + 1):
        for removed in combinations(definitions, count):
            word, _ = literal(set(definitions) - set(removed))
            possible.append((removed, bool(oracle(word, word, float("inf")))))
    exact = min(len(removed) for removed, ok in possible if ok)
    result = search(menu, literal, oracle, float("inf"))
    verified = verify_coverage(result, menu, literal)
    assert exact == len(result["selected"]["deletions"]) == result["certified_lower_bound"]
    return {"exhaustive_deletion_sets": len(possible), "repair_minimum": exact, **verified}


def eye_menu(name):
    framed, csv = eye_inputs()
    patterns, _ = catalogue(framed, RECIPES[name])
    other_patterns, _, _ = independent_catalogue(csv, RECIPES[name])
    assert patterns == other_patterns
    primary = build_graph(framed, patterns, "all", TARGET, False)
    incidence = replay_incidence(csv, other_patterns, "all", TARGET, False)
    keys = sorted(key for key, cells in incidence.columns.items() if len(cells) >= 2)
    anchors = {i for i, (signature, offset) in enumerate(keys) if signature[offset] != "."}
    columns = {i: tuple(sorted(incidence.columns[key])) for i, key in enumerate(keys)}
    rows = tuple(row[1:] for row in framed)
    menu = Columns(rows, columns, anchors)
    patterns_by_signature = {pattern.signature: pattern for pattern in patterns}
    independent_rows = tuple(row[1:] for row in csv)
    assert independent_rows == rows

    def independent(kept):
        mask = frozenset((signature, start, offset)
                         for i in set(columns) - kept
                         for signature, offset in (keys[i],)
                         for start in patterns_by_signature[signature].starts)
        graph = build_graph(framed, patterns, "all", TARGET, False, mask=mask)
        replay = replay_incidence(csv, other_patterns, "all", TARGET, False, mask=mask)
        assert replay.labels == graph.labels
        origins = {pair for cells in replay.columns.values() for pair in combinations(sorted(cells), 2)}
        assert set(graph.edges) == origins and all(graph.edges[pair] == replay.origins(*pair) for pair in origins)
        words = tuple(tuple(menu.index[replay.labels[cell]] for cell in panel) for panel in menu.body)
        return words, len(origins)

    assert len(primary.edges) == independent(set(columns))[1]
    assert menu.partition(set(columns)) == independent(set(columns))[0]
    return menu, independent, independent_rows, keys


def run_catalogue(name):
    started = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (225, 225))
    deadline = started + 207
    menu, independent, other_rows, keys = eye_menu(name)
    alphabet = tuple(sorted(set().union(*menu.rows)))

    def oracle(words, other, limit):
        test = decide_tagged(words, menu.rows, other, other_rows, 83, alphabet, 35124, limit,
                             run_integer=False)
        return {key: v for key, v in test.items() if key in ("status", "replay", "witness", "capped")}

    result = search(menu, independent, oracle, deadline)
    result.update(catalogue=name, removable_columns=len(menu.removable), anchor_columns=len(menu.anchors),
                  column_ids=keys, cpu_seconds=process_time() - started)
    path = RESULTS / f"{name}_column_repair.json"
    save(path.stem, result)
    result = json.loads(path.read_text())
    try:
        result["independent_replay"] = verify_coverage(result, menu, independent, started + 223)
        if "selected" in result:
            selected = result["selected"]
            witness = selected["witness"]
            kept = menu.anchors | (menu.removable - set(selected["deletions"]))
            words, replay_links = independent(kept)
            replay = verify_physical(witness, words, other_rows, alphabet)
            assert replay == selected["replay"] and replay_links == selected["replayed_links"]
            cost = len(selected["deletions"])
            result.update({"repair_upper_bound": cost, "exact": cost == result["certified_lower_bound"]})
    except BudgetReached:
        result["replay_capped"] = True
    result["cpu_seconds"] = process_time() - started
    save(path.stem, result)
    print(name, result["certified_lower_bound"], result.get("repair_upper_bound"),
          result.get("exact"), result["cpu_seconds"], len(result["states"]),
          result.get("independent_replay"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "september_100_3", "constructive_100_2"))
    args = parser.parse_args()
    if args.stage == "controls":
        data = {"disjoint": exact_control(False), "redundant": exact_control(True)}
        save("column_controls", data)
        print(data)
    else:
        run_catalogue(args.stage)


if __name__ == "__main__":
    main()
