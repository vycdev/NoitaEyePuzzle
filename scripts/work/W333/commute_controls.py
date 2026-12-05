"""Exhaustive small physical oracles and matched full-inventory controls."""

from itertools import combinations, permutations, product
from random import Random

from commute_linear import (
    Echelon, dense_rref, enumerate_gauge, evaluate, find_injective, gauged_forms,
    independent_collisions, independent_exhaustion, independent_prefix_replay,
    prefix_collisions, prefix_system, replay_deck, scalar_witness,
)


def canonical(values):
    seen = {}
    return tuple(seen.setdefault(value, len(seen)) for value in values)


def full_patterns(length, prime):
    """All restricted growth strings with exactly prime different names."""
    def extend(prefix, names):
        if len(prefix) == length:
            if names == prime:
                yield prefix
            return
        if names + length - len(prefix) >= prime:
            for value in range(min(prime, names + 1)):
                yield from extend((*prefix, value), max(names, value + 1))

    return tuple(extend((), 0))


def trace(word, maps, reset):
    deck = reset
    glyphs = []
    for action in word:
        deck = tuple(deck[site] for site in maps[action])
        glyphs.append(deck[0])
    return tuple(glyphs)


def commute(maps, prime):
    return all(a[b[site]] == b[a[site]] for a, b in combinations(maps, 2) for site in range(prime))


def decide(words, rows, prime):
    system, cards, actions = prefix_system(words, rows, prime)
    assert len(cards) == prime
    pairs, proofs, groups = prefix_collisions(system, cards)
    alternative, rank = independent_collisions(words, rows, cards, prime)
    assert pairs == alternative and rank + len(actions) == len(system.pivots)
    assert pairs == {pair for group in groups for pair in combinations(group, 2)}
    checked_terms = independent_prefix_replay(proofs, words, rows, prime)
    if pairs:
        return "COLLISION", {"pairs": len(pairs), "terms": checked_terms}, proofs
    forms = gauged_forms(system, prime)
    assignment, nodes = find_injective(forms, prime)
    if assignment is None:
        impossible, count = independent_exhaustion(words, rows, cards, prime)
        assert impossible
        return "EXHAUSTED", {"assignments": count, "nodes": nodes}, proofs
    witness = scalar_witness(evaluate(forms, assignment, prime), cards, words, rows, prime)
    verification = replay_deck(witness, words, rows, prime)
    return "FEASIBLE", verification, proofs


def extrapolate_tiny(prime, replay_decks):
    sites = tuple(range(prime))
    perms = list(permutations(sites))
    words = tuple(word for length in range(1, 4) for word in product(range(2), repeat=length))
    menus = tuple(product(range(len(words)), repeat=2))
    commuting = {indices: set() for indices in menus}
    unrestricted = {indices: set() for indices in menus}
    commuting_keys = 0
    for maps in product(perms, repeat=2):
        abelian = commute(maps, prime)
        commuting_keys += abelian
        traces = [trace(word, maps, sites) for word in words]
        for i, j in menus:
            read = traces[i] + traces[j]
            if len(set(read)) != prime:
                continue
            pattern = canonical(read)
            unrestricted[i, j].add(pattern)
            if abelian:
                commuting[i, j].add(pattern)

    patterns = {length: full_patterns(length, prime) for length in range(2, 7)}
    stats = {"permutation_pairs": len(perms) ** 2, "commuting_pairs": commuting_keys,
             "word_menus": len(menus), "physical_trace_pairs": len(perms) ** 2 * len(menus),
             "queries": 0, "positive": 0, "collision": 0, "injectivity_only": 0,
             "unrestricted_only": 0}
    selected = None
    for i, j in menus:
        word_pair = (words[i], words[j])
        cut = len(words[i])
        positives = commuting[i, j]
        for pattern in patterns[cut + len(words[j])]:
            rows = (pattern[:cut], pattern[cut:])
            status, _, _ = decide(word_pair, rows, prime)
            assert (status == "FEASIBLE") == (pattern in positives)
            stats["queries"] += 1
            stats[{"FEASIBLE": "positive", "COLLISION": "collision",
                   "EXHAUSTED": "injectivity_only"}[status]] += 1
            stats["unrestricted_only"] += pattern not in positives and pattern in unrestricted[i, j]
            if selected is None and positives and status == "COLLISION" and pattern in unrestricted[i, j]:
                selected = (word_pair, min(positives), pattern)
    assert selected is not None
    word_pair, positive, negative = selected
    arms = {}
    for label, chosen in (("positive", positive), ("negative", negative)):
        for maps in product(perms, repeat=2):
            if commute(maps, prime) != (label == "positive"):
                continue
            rows = tuple(trace(word, maps, sites) for word in word_pair)
            if canonical(rows[0] + rows[1]) != chosen:
                continue
            assert replay_decks(word_pair, rows, (0, 0), {0: maps[0], 1: maps[1], 2: sites},
                                dict(enumerate(sites)), 0, 2) == sum(map(len, rows))
            status, stats_arm, _ = decide(word_pair, rows, prime)
            arms[label] = {"maps": maps, "outcomes": rows, "status": status, **stats_arm}
            break
        else:
            raise AssertionError("no physical key for oracle-selected control")
    return {**stats, "matched_words": word_pair, "matched": arms}


def five_point_control():
    # x0=s; x1=s+a; x2=s+b; x3=s+a+b; x4=s+2a+3b.
    equations = ({1: 1, 0: 4}, {4: 1, 2: 4, 3: 4, 0: 1},
                 {5: 1, 2: 3, 3: 2, 0: 4})
    system = Echelon(5)
    for row in equations:
        system.insert(row.copy())
    pairs, _, _ = prefix_collisions(system, tuple(range(5)))
    assert not pairs
    coefficients, nodes = find_injective(gauged_forms(system, 5), 5)
    assert coefficients is None
    full = [(s, (s + a) % 5, (s + b) % 5, (s + a + b) % 5, (s + 2 * a + 3 * b) % 5)
            for s, a, b in product(range(5), repeat=3)]
    assert len(full) == 125 and all(len(set(values)) < 5 for values in full)
    assert all(any(v[i] != v[j] for v in full) for i, j in combinations(range(5), 2))
    matrix = [[row.get(col, 0) for col in range(6)] + [0] for row in equations]
    matrix.extend(([0, 1, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 1]))
    reduced, pivots = dense_rref(matrix, 6, 5)
    assert enumerate_gauge(reduced, pivots, 6, 5) == (True, 5)
    return {"full_assignments": len(full), "gauge_assignments": 5, "proof_nodes": nodes}


def full_inventory(replay_decks):
    prime = 83
    sites = tuple(range(prime))
    rng = Random(33301)
    words = tuple(tuple(rng.randrange(5) for _ in range(114)) for _ in range(9))
    reset = tuple(rng.sample(sites, len(sites)))
    steps = (1, 3, 10, 23, 47)
    maps = {
        "positive": tuple(tuple((site + shift) % prime for site in sites) for shift in steps),
        "negative": tuple(tuple(rng.sample(sites, len(sites))) for _ in steps),
    }
    results = {}
    for label, actions in maps.items():
        assert commute(actions, prime) == (label == "positive")
        rows = tuple(trace(word, actions, reset) for word in words)
        assert len(set().union(*rows)) == prime
        tables = {**dict(enumerate(actions)), 5: reset}
        assert replay_decks(words, rows, (0,) * len(words), tables,
                            dict(enumerate(sites)), 0, 5) == sum(map(len, rows))
        status, statistics, proofs = decide(words, rows, prime)
        assert status == ("FEASIBLE" if label == "positive" else "COLLISION")
        results[label] = {"status": status, "seen_glyphs": prime, "observations": sum(map(len, rows)),
                          **statistics}
        if label == "negative":
            certificate = proofs[0]
            panel, t, coefficient = certificate["terms"][0]
            corrupt = {**certificate, "terms": [[panel, t, coefficient % (prime - 1) + 1],
                                                 *certificate["terms"][1:]]}
            try:
                independent_prefix_replay([corrupt], words, rows, prime)
            except AssertionError:
                results[label]["corrupt_certificate_rejected"] = True
            else:
                raise AssertionError("certificate verifier accepted a changed coefficient")
    return results


def controls(replay_decks):
    return {
        "full_inventory": full_inventory(replay_decks),
        "noninjective_without_a_forced_pair": five_point_control(),
        "tiny": {prime: extrapolate_tiny(prime, replay_decks) for prime in (3, 5)},
    }
