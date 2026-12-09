"""Linear chart forms and exact repertoire constraints for W422 masks."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from math import gcd
from pathlib import Path
import sys
from time import process_time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W422"))

from classify import (Columns, Independent, difference, load, model, normalize, project,
                      value, words_from_audit)
from commute_linear import Echelon

RESULTS = ROOT / "results/work/W432"
GENERATED = ROOT / "generated/work_W432"
PRIME = 83
CAP = 29
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
SEED = 20261203432


def save(path, data):
    encoded = json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n"
    if path.parent == RESULTS:
        assert len(encoded.encode()) < 2 ** 20
    temp = path.with_suffix(".tmp")
    temp.write_text(encoded)
    temp.replace(path)


def projected(menu, kept, prime, deadline):
    words, glyphs, actions, rank = project(menu, kept, prime, deadline)
    first_only = {word[0] for word in words} - {a for word in words for a in word[1:]}
    actions.update({action: {-1 - action: 1} for action in first_only})
    return words, glyphs, actions, rank, first_only


def prefix_problem(audit, kept, prime, deadline):
    """Use repeat-prefix differences with action variables as the only unknowns."""
    words = words_from_audit(audit, kept)
    action_ids = sorted(set().union(*words))
    # Reverse the order to use pivots unrelated to the chart route.
    index = dict(zip(action_ids, reversed(range(1, len(action_ids) + 1))))
    basis = Echelon(prime)
    prefixes = {}
    for panel, (row, word) in enumerate(zip(audit.rows, words)):
        counts = {}
        for glyph, action in zip(row[1:], word[1:]):
            column = index[action]
            counts[column] = (counts.get(column, 0) + 1) % prime
            if not counts[column]:
                del counts[column]
        # Walk backwards. This builds every prefix without any chart differences.
        following = counts
        by_glyph = {row[0]: {}}
        for step in range(len(row) - 1, 0, -1):
            assert process_time() < deadline, "independent prefix deadline"
            previous = by_glyph.setdefault(row[step], following)
            basis.insert(difference(following, previous, prime))
            following = following.copy()
            column = index[word[step]]
            following[column] = (following.get(column, 0) - 1) % prime
            if not following[column]:
                del following[column]
        assert not following
        prefixes.update({(panel, glyph): row for glyph, row in by_glyph.items()})
    return (words, {card: basis.reduce(row.copy())[0] for card, row in prefixes.items()},
            {action: basis.reduce({col: 1})[0] for action, col in index.items()})


def independent_projection(menu, audit, kept, prime, primary, deadline):
    independent = prefix_problem(audit, kept, prime, deadline)
    words, cards, actions, _, first_only = primary
    other_words, other_cards, other_actions = independent
    assert words == other_words and actions.keys() == other_actions.keys()
    assert cards.keys() == other_cards.keys()

    def variables(forms):
        return set().union(*(row.keys() for row in forms.values()))

    def substitute(row, mapping):
        result = Counter()
        for column, coefficient in row.items():
            for key, weight in mapping[column].items():
                result[key] += coefficient * weight
        return {key: v % prime for key, v in result.items() if v % prime}

    mapping = {i: other_cards[card] for i, card in enumerate(menu.cards, 1)
               if cards[card] == {i: 1}}
    mapping.update({-1 - action: other_actions[action] for action in first_only})
    action_coordinates = dict(zip(sorted(actions), reversed(range(1, len(actions) + 1))))
    back = {action_coordinates[a]: actions[a] for a, row in other_actions.items()
            if row == {action_coordinates[a]: 1}}
    assert mapping.keys() == variables(cards) | variables(actions)
    assert back.keys() == variables(other_cards) | variables(other_actions)
    for one, two in ((cards, other_cards), (actions, other_actions)):
        for key in one:
            assert substitute(one[key], mapping) == two[key]
            assert substitute(two[key], back) == one[key]
    return independent


def form_key(row, prime):
    return normalize(tuple(sorted(row.items())), prime) if row else ()


def glyph_pairs(glyphs):
    panels = defaultdict(list)
    for card in sorted(glyphs):
        panels[card[0]].append(card)
    for cards in panels.values():
        yield from combinations(cards, 2)


def conflict_graph(glyphs, actions, prime):
    separations = {}
    for a, b in glyph_pairs(glyphs):
        row = difference(glyphs[a], glyphs[b], prime)
        if row:
            k = form_key(row, prime)
            separations.setdefault(k, (a, b, row[k[0][0]]))
    distinct = {}
    for action, row in sorted(actions.items()):
        distinct.setdefault(tuple(sorted(row.items())), action)
    representatives = sorted(distinct.values())
    edges = [0] * len(representatives)
    for i, j in combinations(range(len(edges)), 2):
        row = difference(actions[representatives[i]], actions[representatives[j]], prime)
        key = form_key(row, prime)
        if key in separations:
            edges[i] |= 1 << j
            edges[j] |= 1 << i
    return representatives, edges, separations


def clique(edges, deadline):
    """Greedy coloring supplies an upper bound on the unchecked DFS suffix."""
    best = []
    nodes = 0
    # Relabel by descending degree to lead the greedy coloring with dense vertices.
    order = sorted(range(len(edges)), key=lambda i: (-bin(edges[i]).count("1"), i))
    order_index = {i: k for k, i in enumerate(order)}
    neighbors = [0] * len(order)
    for k, i in enumerate(order):
        neighbors[k] = sum(1 << order_index[j] for j in order if edges[i] >> j & 1)

    def visit(available, chosen):
        nonlocal best, nodes
        nodes += 1
        if process_time() >= deadline:
            raise TimeoutError
        if len(chosen) > len(best):
            best = chosen
        colored = []
        remaining = available
        color = 0
        while remaining:
            color += 1
            independent = remaining
            while independent:
                bit = independent & -independent
                v = bit.bit_length() - 1
                colored.append((v, bit, color))
                independent &= ~(bit | neighbors[v])
                remaining ^= bit
        for v, bit, color in reversed(colored):
            if len(chosen) + color <= len(best):
                return
            visit(available & neighbors[v], chosen + [v])
            available ^= bit

    maximum = True
    try:
        visit((1 << len(edges)) - 1, [])
    except TimeoutError:
        maximum = False
    return sorted(order[i] for i in best), maximum, nodes


def pair_certificate(chosen, glyphs, actions, separations, prime):
    proof = []
    for left, right in combinations(chosen, 2):
        row = difference(actions[left], actions[right], prime)
        key = form_key(row, prime)
        a, b, divisor = separations[key]
        scalar = row[key[0][0]] * pow(divisor, -1, prime) % prime
        proof.append((left, right, a, b, scalar))
    return proof


def check_clique(chosen, proof, glyphs, actions, prime):
    assert len(set(chosen)) == len(chosen) and set(chosen) <= actions.keys()
    pending = set(combinations(chosen, 2))
    for left, right, a, b, scalar in proof:
        pending.remove((left, right))
        a, b = tuple(a), tuple(b)
        assert a != b and a[0] == b[0] and 0 < scalar < prime
        row = difference(glyphs[a], glyphs[b], prime)
        assert row and {k: v * scalar % prime for k, v in row.items()} == difference(
            actions[left], actions[right], prime)
    assert not pending
    return len(proof)


def literal_witness(rows, words, glyphs, actions, parameters, prime, alphabet):
    scalars = {a: value(expr, parameters, prime) for a, expr in actions.items()}
    decks = []
    for panel, (row, word) in enumerate(zip(rows, words)):
        start = value(glyphs[panel, row[0]], parameters, prime) - scalars[word[0]]
        placed = {(value(glyphs[panel, g], parameters, prime) - start) % prime: g for g in set(row)}
        assert len(placed) == len(set(row))
        remaining = iter(sorted(set(alphabet) - set(row)))
        decks.append(tuple(placed[i] if i in placed else next(remaining) for i in range(len(alphabet))))
    assert gcd(prime, *scalars.values()) == 1
    return {"orbit_size": prime, "reset_decks": decks, "action_scalars": sorted(scalars.items())}


def chart_seed(menu, witness, actions, prime):
    parameters = model.warm_parameters(menu, witness, prime)
    for a, delta in witness["action_scalars"]:
        parameters[-1 - a] = delta
    assert all(value(actions[a], parameters, prime) == delta for a, delta in witness["action_scalars"])
    return parameters
