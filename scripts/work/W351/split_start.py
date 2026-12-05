"""Decide commuting pullback moves with a common chart and free starts."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W333"))
from commute_linear import (
    BudgetReached, Echelon, add_scaled, checkpoint, dense_rref, enumerate_gauge,
    evaluate, find_injective, gauged_forms,
)
from commute_integer import IntegerRows


def overlap(rows):
    inventories = tuple(map(set, rows))
    edges = {(p, q): tuple(sorted(inventories[p] & inventories[q]))
             for p, q in combinations(range(len(rows)), 2) if inventories[p] & inventories[q]}
    by_glyph = defaultdict(set)
    for p, row in enumerate(rows):
        for glyph in row:
            by_glyph[glyph].add(p)
    independent = defaultdict(list)
    for glyph, panels in by_glyph.items():
        for pair in combinations(sorted(panels), 2):
            independent[pair].append(glyph)
    assert edges == {pair: tuple(sorted(glyphs)) for pair, glyphs in independent.items()}
    clusters = [{p} for p in range(len(rows))]
    for p, q in edges:
        left, right = clusters[p], clusters[q]
        if left is not right:
            merged = left | right
            for index in merged:
                clusters[index] = merged
    components = sorted({tuple(sorted(group)) for group in clusters})
    return {
        "inventory_sizes": [len(x) for x in inventories],
        "edges": [[p, q, glyphs] for (p, q), glyphs in edges.items()],
        "components": [{"panels": panels, "glyphs": sorted(set().union(*(inventories[p] for p in panels)))}
                       for panels in components],
    }


def inventory(rows):
    return tuple(sorted(set().union(*rows)))


def transitions(words, rows, cards, panels=None, retag=False):
    """Eliminate free predecessors, then compare occurrences with a seen predecessor."""
    indices = {card: i for i, card in enumerate(cards, 1)}
    representatives = {}
    equations, references = [], []
    selected = range(len(rows)) if panels is None else panels
    for p in selected:
        word, row = words[p], rows[p]
        assert len(word) == len(row) and row
        named = tuple((p, glyph) for glyph in row) if retag else row
        for t in range(2, len(row) + 1):
            action = word[t - 1]
            previous, current = indices[named[t - 2]], indices[named[t - 1]]
            a, b, q, u = representatives.setdefault(action, (previous, current, p, t))
            if (previous, current) != (a, b):
                equation = Counter((current, a))
                equation.subtract((previous, b))
                equations.append({col: value for col, value in equation.items() if value})
                references.append(((p, t), (q, u)))
    return equations, references


def literal_prefix(words, rows, cards, prime, deadline):
    """Independent system. Keep each panel's pre-first position as its own variable."""
    actions = sorted(set().union(*words))
    last_glyph = len(cards)
    last_start = last_glyph + len(rows)
    card_index = {glyph: col for col, glyph in enumerate(cards, 1)}
    action_index = {action: col for col, action in enumerate(actions, last_start + 1)}
    system = Echelon(prime)
    for p, row in enumerate(rows):
        for t, glyph in enumerate(row, 1):
            checkpoint(deadline)
            counts = Counter(action_index[action] for action in words[p][:t])
            equation = {col: -value % prime for col, value in counts.items() if value % prime}
            equation[card_index[glyph]] = 1
            equation[last_glyph + 1 + p] = prime - 1
            system.insert(equation)
    action_rank = sum(col > last_start for col in system.pivots)
    start_rank = sum(last_glyph < col <= last_start for col in system.pivots)
    first_only = {word[0] for word in words} - {a for word in words for a in word[1:]}
    assert action_rank == len(actions) and start_rank == len(rows) - len(first_only)
    return system, action_rank, start_rank


def build_field(generators, prime, deadline):
    system = Echelon(prime)
    for origin, generator in enumerate(generators):
        checkpoint(deadline)
        system.insert({i: v % prime for i, v in generator.items() if v % prime}, origin)
    return system


def build_integers(generators, deadline):
    system = IntegerRows()
    for origin, generator in enumerate(generators):
        system.insert(generator.copy(), origin, deadline)
    system.verify_basis(generators, deadline)
    return system


def original_terms(lineage, refs, modulus):
    weights = Counter()
    for index, value in lineage.items():
        for (p, t), sign in zip(refs[index], (1, -1)):
            weights[p, t] += value * sign
            if t > 1:
                weights[p, t - 1] -= value * sign
    return [[p, t, v] for (p, t), weight in sorted(weights.items())
            if (v := weight % modulus if modulus else weight)]


def replay_certificate(certificate, words, rows, modulus, retag=False):
    """Check original prefix rows by suffix sums, including each start separately."""
    by_panel = defaultdict(dict)
    for p, t, weight in certificate["terms"]:
        assert 0 <= p < len(words) and 1 <= t <= len(words[p])
        assert t not in by_panel[p] and weight
        assert not modulus or 0 < weight < modulus
        by_panel[p][t] = weight
    glyphs, actions = Counter(), Counter()
    for p, panel in by_panel.items():
        carry = 0
        for t in range(max(panel), 0, -1):
            weight = panel.get(t, 0)
            carry += weight
            glyph = rows[p][t - 1]
            glyphs[(p, glyph) if retag else glyph] += weight
            actions[words[p][t - 1]] -= carry
        assert not (carry % modulus if modulus else carry), (p, carry)
    assert all(not (v % modulus if modulus else v) for v in actions.values())
    a, b = certificate["cards"]
    assert a != b
    if retag:
        a, b = tuple(a), tuple(b)
        assert a[0] == b[0]
    assert {g: v for g, w in glyphs.items() if (v := w % modulus if modulus else w)} == {
        a: 1, b: modulus - 1 if modulus else -1,
    }
    return len(certificate["terms"])


def collisions(cards, refs, decide, modulus, words, rows, deadline, retag=False):
    """Materialize and independently check all forced pairs using star certificates."""
    pairs, stars, all_terms, groups = set(), [], 0, []
    component_pairs = ([i for i, card in enumerate(cards, 1) if card[0] == p]
                       for p in range(len(rows))) if retag else (range(1, len(cards) + 1),)
    for indices in component_pairs:
        pending = set(indices)
        for i in indices:
            if i not in pending:
                continue
            pending.remove(i)
            members = {i: {}}
            for j in sorted(pending):
                checkpoint(deadline)
                valid, proof = decide({i: 1, j: modulus - 1 if modulus else -1})
                if not valid:
                    continue
                pending.remove(j)
                terms = original_terms(proof, refs, modulus)
                cert = {"cards": [cards[i - 1], cards[j - 1]], "terms": terms}
                stars.append(cert)
                members[j] = {(p, t): value for p, t, value in terms}
            if len(members) > 1:
                groups.append([cards[j - 1] for j in members])
            for a, b in combinations(members, 2):
                checkpoint(deadline)
                # (x[root] - x[b]) - (x[root] - x[a]) is x[a] - x[b].
                weights = Counter(members[b])
                weights.subtract(members[a])
                terms = [[p, t, v] for (p, t), w in sorted(weights.items())
                         if (v := w % modulus if modulus else w)]
                pair = cards[a - 1], cards[b - 1]
                all_terms += replay_certificate({"cards": pair, "terms": terms},
                                                words, rows, modulus, retag)
                pairs.add(pair)
    return pairs, {"forced_pairs": len(pairs), "forced_equalities": groups,
                   "star_certificates": stars, "all_pair_replayed_terms": all_terms}


def field_proofs(system, cards, refs, independent_words, independent_rows, prime, deadline):
    def contains(query):
        residual, proof = system.reduce(query)
        return not residual, proof

    return collisions(cards, refs, contains, prime, independent_words, independent_rows, deadline)


def integer_form(column, pivots):
    """Descend through positive integer pivots to a canonical lattice coset."""
    row = {column: 1}
    for pivot, (basis_row, _) in pivots:
        quotient = row.get(pivot, 0) // basis_row[pivot]
        if quotient:
            for i, coeff in basis_row.items():
                remainder = row.get(i, 0) - quotient * coeff
                if remainder:
                    row[i] = remainder
                else:
                    row.pop(i, None)
    return tuple(sorted(row.items()))


def integer_proofs(system, cards, refs, independent_words, independent_rows, deadline, retag=False):
    def contains(query):
        return system.reduce(query, with_proof=True)

    pivots = sorted(system.basis.items(), reverse=True)
    forms = {card: integer_form(i, pivots) for i, card in enumerate(cards, 1)}
    expected = {(a, b) for a, b in combinations(cards, 2)
                if (not retag or a[0] == b[0]) and forms[a] == forms[b]}
    pairs, record = collisions(cards, refs, contains, None, independent_words,
                               independent_rows, deadline, retag)
    assert pairs == expected
    return pairs, {**record, "rank": len(system.basis),
                   "nonunit_pivots": [[col, row[col]] for col, (row, _) in sorted(system.basis.items())
                                      if row[col] != 1]}


def physical_replay(witness, words, rows, prime):
    coordinates = dict(witness["coordinates"])
    shifts = dict(witness["action_scalars"])
    assert coordinates.keys() == set().union(*rows) and set(coordinates.values()) == set(range(prime))
    assert shifts.keys() == set().union(*words)
    site_labels = {site: glyph for glyph, site in coordinates.items()}
    perms = {a: tuple((site + shift) % prime for site in range(prime)) for a, shift in shifts.items()}
    reads = reverse_steps = 0
    for p, (word, row) in enumerate(zip(words, rows)):
        start = witness["starts"][p]
        reset = tuple(site_labels[(site + start) % prime] for site in range(prime))
        deck = reset
        for action, expected in zip(word, row):
            deck = tuple(deck[site] for site in perms[action])
            assert deck[0] == expected
            reads += 1
        for t, expected in enumerate(row, 1):
            site = 0
            for action in reversed(word[:t]):
                site = perms[action][site]
                reverse_steps += 1
            assert reset[site] == expected
    return {"physical_reads": reads, "reverse_action_steps": reverse_steps}


def complete(system, alternative, words, rows, other_words, other_rows, cards, prime, deadline):
    # W333's form solver reserves column zero for a start, so pin that unused column.
    system.insert({0: 1})
    forms = gauged_forms(system, len(cards))
    assignment, nodes = find_injective(forms, prime, deadline)
    outcome = {"completion_nodes": nodes, "completion_dimension": len(forms[0]) - 1}
    if assignment is None:
        width = len(cards) + 1
        matrix = [[row.get(col, 0) for col in range(width)] + [0]
                  for pivot, (row, _) in alternative.pivots.items() if pivot <= len(cards)]
        for col, rhs in ((0, 0), (1, 0), (2, 1)):
            constraint = [int(i == col) for i in range(width)] + [rhs]
            matrix.append(constraint)
        reduced, pivots = dense_rref(matrix, width, prime)
        impossible, count = enumerate_gauge(reduced, pivots, width, prime, deadline)
        assert impossible
        return {**outcome, "status": "EXHAUSTED", "independent_assignments": count}
    coordinates = dict(zip(cards, evaluate(forms, assignment, prime)[1:]))
    actions = {}
    for word, row in zip(words, rows):
        for t in range(1, len(row)):
            delta = (coordinates[row[t]] - coordinates[row[t - 1]]) % prime
            assert actions.setdefault(word[t], delta) == delta
    for word in words:
        actions.setdefault(word[0], 0)
    starts = [(coordinates[row[0]] - actions[word[0]]) % prime for word, row in zip(words, rows)]
    witness = {"coordinates": sorted(coordinates.items()), "action_scalars": sorted(actions.items()),
               "starts": starts}
    return {**outcome, "status": "FEASIBLE", "witness": witness,
            "replay": physical_replay(witness, other_words, other_rows, prime)}


def decide(words, rows, other_words, other_rows, prime, deadline, topology, run_integer=True):
    result = {"status": "UNKNOWN"}
    try:
        if len(topology["components"]) != 1:
            records = []
            for group in topology["components"]:
                cards = tuple(group["glyphs"])
                generators, refs = transitions(words, rows, cards, group["panels"])
                lattice = build_integers(generators, deadline)
                _, record = integer_proofs(lattice, cards, refs, other_words, other_rows, deadline)
                records.append(record)
            found = any(record["forced_pairs"] for record in records)
            return {"status": "INTEGER_COLLISION" if found else "UNKNOWN",
                    "prime_reduction": False, "component_integer_proofs": records}
        cards = inventory(rows)
        if len(cards) != prime:
            return {**result, "prime_reduction": False, "reason": "incomplete orbit inventory"}
        generators, refs = transitions(words, rows, cards)
        field = build_field(generators, prime, deadline)
        alternative, action_rank, start_rank = literal_prefix(other_words, other_rows, cards, prime, deadline)
        assert len(field.pivots) + start_rank + action_rank == len(alternative.pivots)
        pairs, detail = field_proofs(field, cards, refs, other_words, other_rows, prime, deadline)
        forms = [alternative.reduce({i: 1})[0] for i in range(1, len(cards) + 1)]
        assert pairs == {(cards[i], cards[j]) for i, j in combinations(range(len(cards)), 2)
                         if forms[i] == forms[j]}
        result.update({"prime_reduction": True, "action_classes": action_rank,
                       "start_rank": start_rank, "prefix_rank": len(alternative.pivots),
                       "difference_rank": len(field.pivots), "displacement_rows": len(generators),
                       "tested_pairs": len(cards) * (len(cards) - 1) // 2, "field": detail})
        if pairs:
            result["status"] = "COLLISION"
        if run_integer:
            system = build_integers(generators, deadline)
            integer_pairs, result["integers"] = integer_proofs(system, cards, refs, other_words,
                                                              other_rows, deadline)
            assert integer_pairs <= pairs
        if not pairs:
            result.update(complete(field, alternative, words, rows, other_words, other_rows,
                                   cards, prime, deadline))
    except BudgetReached:
        result["capped"] = True
    return result
