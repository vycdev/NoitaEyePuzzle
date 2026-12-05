"""Use integer certificates to test the same commutation premise at any orbit size."""

import argparse
import json
import math
import resource
from collections import Counter
from itertools import combinations, product
from time import process_time

from commute_controls import commute, trace
from commute_linear import BudgetReached, checkpoint, independent_collisions
from run_commute import (
    CATALOGUE_CPU, PRIME, RECIPES, RESULTS, TARGET, catalogue_inputs, eye_inputs, replay_decks, save,
)
from graph import action_words, build_graph, replay_incidence


def subtract(target, source, times):
    for column, value in source.items():
        coefficient = target.get(column, 0) - times * value
        if coefficient:
            target[column] = coefficient
        else:
            target.pop(column, None)


class IntegerRows:
    """Descending-pivot integral row basis built using only unimodular operations."""

    def __init__(self):
        self.basis = {}

    def insert(self, row, origin, deadline):
        lineage = {origin: 1}
        while row:
            checkpoint(deadline)
            col = max(row)
            old = self.basis.get(col)
            if old is None:
                if row[col] < 0:
                    row = {key: -value for key, value in row.items()}
                    lineage = {key: -value for key, value in lineage.items()}
                self.basis[col] = row, lineage
                return
            pivot, history = old
            quotient, remainder = divmod(row[col], pivot[col])
            if quotient:
                subtract(row, pivot, quotient)
                subtract(lineage, history, quotient)
            if remainder:
                assert row[col] == remainder < pivot[col]
                self.basis[col] = row, lineage
                row, lineage = old

    def reduce(self, row, with_proof=False):
        """Return the divisibility obstruction or the integer combination proving membership."""
        proof = {}
        while row:
            col = max(row)
            if col not in self.basis:
                return False, (col, row[col], 0)
            pivot, lineage = self.basis[col]
            quotient, remainder = divmod(row[col], pivot[col])
            if remainder:
                return False, (col, row[col], pivot[col])
            subtract(row, pivot, quotient)
            if with_proof:
                subtract(proof, lineage, -quotient)
        return True, proof

    def verify_basis(self, generators, deadline):
        for col, (row, lineage) in self.basis.items():
            checkpoint(deadline)
            assert row[col] > 0 and col == max(row)
            actual = {}
            for i, coefficient in lineage.items():
                subtract(actual, generators[i], -coefficient)
            assert actual == row
        assert all(self.reduce(row.copy())[0] for row in generators)


def lattice(words, rows, deadline):
    cards = sorted(set().union(*rows))
    indices = {glyph: col for col, glyph in enumerate(cards, 1)}
    representatives = {}
    source_rows = []
    references = []
    for p, (word, row) in enumerate(zip(words, rows)):
        previous = 0
        for t, (action, glyph) in enumerate(zip(word, row), 1):
            current = indices[glyph]
            a, b, q, j = representatives.setdefault(action, (previous, current, p, t))
            if (previous, current) != (a, b):
                counts = Counter((current, a))
                counts.subtract((previous, b))
                source_rows.append({col: coefficient for col, coefficient in counts.items() if coefficient})
                references.append(((p, t), (q, j)))
            previous = current
    system = IntegerRows()
    for i, row in enumerate(source_rows):
        system.insert(row.copy(), i, deadline)
    system.verify_basis(source_rows, deadline)
    return system, cards, references


def verify_original(certificate, words, rows):
    a, b = certificate["cards"]
    total = {}
    cells = set()
    for p, t, multiplier in certificate["terms"]:
        assert 0 <= p < len(words) and 1 <= t <= len(words[p]) and multiplier
        assert (p, t) not in cells
        cells.add((p, t))
        subtract(total, {("glyph", rows[p][t - 1]): 1, ("start", None): -1}, -multiplier)
        count = Counter(words[p][:t])
        subtract(total, {("action", action): n for action, n in count.items()}, multiplier)
    assert total == {("glyph", a): 1, ("glyph", b): -1}
    return len(cells)


def integer_collisions(words, rows, other_words, other_rows, deadline=float("inf")):
    system, cards, references = lattice(words, rows, deadline)
    classes = []
    collisions = set()
    proofs = []
    for i, j in combinations(range(len(cards)), 2):
        checkpoint(deadline)
        query = {i + 1: 1, j + 1: -1}
        valid, _ = system.reduce(query.copy())
        if not valid:
            continue
        collisions.add((cards[i], cards[j]))
        if not any(j in group for group in classes):
            group = next((group for group in classes if i in group), None)
            if group is None:
                group = {i}
                classes.append(group)
            group.add(j)
            valid, lineage = system.reduce(query, with_proof=True)
            assert valid
            terms = Counter()
            for reference, weight in lineage.items():
                first, second = references[reference]
                for (p, t), sign in ((first, 1), (second, -1)):
                    terms[p, t] += sign * weight
                    if t > 1:
                        terms[p, t - 1] -= sign * weight
            cert = {"cards": [cards[i], cards[j]],
                    "terms": [[p, t, coeff] for (p, t), coeff in sorted(terms.items()) if coeff]}
            verify_original(cert, other_words, other_rows)
            proofs.append(cert)
    assert collisions == {(cards[i], cards[j]) for group in classes
                          for i, j in combinations(sorted(group), 2)}
    return collisions, {
        "integer_rank": len(system.basis),
        "nonunit_pivots": [[col, row[col]] for col, (row, _) in sorted(system.basis.items()) if row[col] != 1],
        "integer_forced_pairs": len(collisions),
        "integer_forced_equalities": [[cards[i] for i in sorted(group)] for group in classes],
        "integer_certificates": proofs,
        "integer_replayed_terms": sum(len(cert["terms"]) for cert in proofs),
    }


def finite_membership(generators, modulus):
    basis = IntegerRows()
    for i, row in enumerate(generators):
        basis.insert(row.copy(), i, float("inf"))
    basis.verify_basis(generators, float("inf"))
    assert all(basis.reduce({col: modulus})[0] for col in (0, 1))
    residues = set()
    for coefficients in product(range(modulus), repeat=len(generators)):
        image = tuple(sum(c * row.get(i, 0) for c, row in zip(coefficients, generators)) % modulus
                      for i in (0, 1))
        residues.add(image)
    queried = tuple(product(range(-modulus, modulus + 1), repeat=2))
    for a, b in queried:
        reduced, _ = basis.reduce({i: x for i, x in enumerate((a, b)) if x})
        assert reduced == ((a % modulus, b % modulus) in residues)
    return {"generators": generators, "quotient_modulus": modulus, "queries": len(queried)}


def physical_controls():
    sites = tuple(range(5))
    maps = (sites, (1, 0, 3, 4, 2), (2, 1, 0, 3, 4))
    words = ((0, 1, 1), (2,), (1, 2), (1, 1, 2), (1, 1, 1, 2))
    assert not commute(maps, 5)
    rows = tuple(trace(word, maps, sites) for word in words)
    maps_by_label = {**dict(enumerate(maps)), 3: sites}
    assert replay_decks(words, rows, (0,) * len(words), maps_by_label,
                        dict(enumerate(sites)), 0, 3) == sum(map(len, rows))
    pairs, mixed = integer_collisions(words, rows, words, rows)
    assert (0, 1) in pairs
    cert = next(cert for cert in mixed["integer_certificates"] if cert["cards"] == [0, 1])
    p, t, value = cert["terms"][0]
    changed = {**cert, "terms": [[p, t, value + PRIME], *cert["terms"][1:]]}
    try:
        verify_original(changed, words, rows)
    except AssertionError:
        mixed["corrupt_integer_certificate_rejected"] = True
    else:
        raise AssertionError("an integer proof changed by 83 must fail exact replay")
    positives = []
    for size in (6, 84):
        reset = tuple(range(size))
        maps = tuple(tuple((s + shift) % size for s in reset) for shift in (0, size // 2, 1))
        assert commute(maps, size)
        words = ((0, 1, 1), (2,) * (size - 2))
        rows = tuple(trace(word, maps, reset) for word in words)
        counted = replay_decks(words, rows, (0, 0), {**dict(enumerate(maps)), 3: reset},
                               dict(enumerate(reset)), 0, 3)
        assert counted == sum(map(len, rows))
        cards = tuple(sorted(set().union(*rows)))
        pairs, stats = integer_collisions(words, rows, words, rows)
        field_pairs, _ = independent_collisions(words, rows, cards, PRIME)
        assert not pairs and (0, size // 2) in field_pairs and len(cards) == size - 1
        positives.append({"physical_sites": size, "observed_sites": len(cards), "observations": counted,
                          "F83_collision_verified": [0, size // 2], **stats})
    return {"mixed_cycles": mixed, "larger_orbits": positives,
            "integer_lattices": [finite_membership(({0: 6}, {1: 4}, {0: 2}), 12),
                                 finite_membership(({0: 3, 1: 2}, {0: 1, 1: 3}), 7)]}


def run_catalogue(catalogue):
    start = process_time()
    previous = {suffix: json.loads((RESULTS / f"{catalogue}{suffix}.json").read_text())
                for suffix in ("", "_short", "_intervals", "_patterns")}
    remaining = math.floor(CATALOGUE_CPU - sum(item["cpu_seconds"] for item in previous.values()))
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = start + remaining - 30
    data = {"catalogue": catalogue, "capped": False, "scopes": {}}
    try:
        framed, csv = eye_inputs()
        _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
        rows = tuple(row[1:] for row in framed)
        other_rows = tuple(row[1:] for row in csv)
        for scope in ("all", "anchor"):
            primary = build_graph(framed, patterns, scope, TARGET, False)
            incidence = replay_incidence(csv, patterns, scope, TARGET, False)
            assert primary.labels == incidence.labels and primary.components[TARGET] == (TARGET,)
            words = action_words(framed, primary.labels)
            other_words = action_words(csv, incidence.labels)
            pairs, stats = integer_collisions(words, rows, other_words, other_rows, deadline)
            field = previous[""] if scope == "all" else previous["_short"]["scopes"][scope]
            field_pairs = {pair for group in field["forced_equalities"] for pair in combinations(group, 2)}
            assert len(field_pairs) == field["forced_pairs"] and pairs <= field_pairs
            data["scopes"][scope] = {**stats, "F83_only_forced_pairs": len(field_pairs - pairs)}
    except BudgetReached:
        data["capped"] = True
    data["cpu_seconds"] = process_time() - start
    save(f"{catalogue}_integer", data)
    print(catalogue, {key: val["integer_forced_pairs"] for key, val in data["scopes"].items()},
          data["cpu_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    stage = parser.parse_args().stage
    if stage == "controls":
        save("integer_controls", physical_controls())
    else:
        run_catalogue(stage)
