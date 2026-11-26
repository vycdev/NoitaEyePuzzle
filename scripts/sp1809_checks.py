"""Exhaustive toy projections and known-key controls for support clauses."""

from collections import Counter
from itertools import combinations, permutations, product
from random import Random

from sp1809_support import SupportSAT, bits, case_from, extract, signature, support_bit


def physical(text, reset, rows, readers):
    """Walk decks explicitly, independently of the support formula."""
    result = []
    for body in text:
        emitted = []
        board = list(reset)
        for letter in body:
            emitted.append(board[readers[letter]])
            advanced = board[1:] + board[:1]
            board = [advanced[old] for old in rows[letter]]
        result.append(emitted)
    return result


def path_possible(window, supports, arcs, n):
    positions = set(bits(window.sites[0]))
    for step, letter in enumerate(window.letters):
        touched = supports[letter]
        successors = set()
        for position in positions:
            source = (position - 1) % n
            choices = (touched - {source}) if source in touched else {source}
            successors.update(destination for destination in choices
                              if window.sites[step + 1] & arcs[letter][source] & (1 << destination))
        positions = successors
    return bool(positions)


def admissible(paths, supports, literals, n):
    return (all(not literals.isdisjoint(clause) for clause in paths.clauses)
            and all(path_possible(window, supports, paths.arcs, n) for window in paths.short))


def toy_checks():
    rng = Random(18090002)
    counts = Counter()
    for index in range(12):
        n, a = (4, 3) if index < 6 else (5, 3)
        width = 2 + index % 2
        sites = rng.sample(range(n), a)
        labels = tuple(range(n))
        permutations_n = list(permutations(labels))
        choices = [row for row in permutations_n if sum(i != v for i, v in enumerate(row)) <= width]
        text = [[1, 2, 0] + rng.choices(range(a), k=3) for _ in range(2)]
        text += [rng.choices(range(a), k=6)]
        cipher = physical(text, rng.choice(permutations_n),
                          [labels, rng.choice(choices), rng.choice(choices)], sites)
        if index % 3 == 2:
            cipher[-1][-1] = (cipher[-1][-1] + 1) % n
        case = case_from(dict(n=n, a=a, sites=sites, crib=text, ciphertext=cipher))
        paths = extract(case)
        support_options = [set(items) for size in range(width + 1) if size != 1
                           for items in combinations(labels, size)]
        projections = [set() for _ in range(a)]
        accepted = set()
        with SupportSAT(case, paths, width) as sat:
            for first, second in product(support_options, repeat=2):
                supports = [set(), first, second]
                literals = {support_bit(n, x, p) * (1 if p in support else -1)
                            for x, support in enumerate(supports) for p in labels}
                expected = admissible(paths, supports, literals, n)
                assert sat.solve(sorted(literals)) == expected
                counts["support_assignments"] += 1
                if expected:
                    accepted.add(frozenset(literals))
                    for x, support in enumerate(supports):
                        projections[x].add(tuple(sorted(support)))
            if accepted:
                assert sat.forced() == set.intersection(*(set(lits) for lits in accepted))
                for x in sat.used:
                    menu = sat.menu(x)
                    result = [tuple(row) for row in menu["candidates"]]
                    expected = projections[x]
                    assert len(result) == min(8, len(expected)) and set(result) <= expected
                    assert menu["complete"] == (len(expected) <= 8)
                    assert list(map(len, result)) == sorted(map(len, expected))[:8]
                    counts["compared_menus"] += 1
            else:
                assert not sat.solve()
                counts["unsat_cases"] += 1
        for reset, first, second in product(permutations_n, choices, choices):
            rows = [labels, first, second]
            counts["enumerated_physical_keys"] += 1
            if physical(text, reset, rows, sites) == cipher:
                assert frozenset(signature(rows, n)) in accepted
                counts["matching_physical_keys"] += 1
        counts["cases"] += 1
    return dict(counts)


def known_checks(packets):
    from el1774_model import proposal
    from nj1775_model import bank
    from wd1806_data import replay

    counts = Counter()
    free_doubles = 0
    rows = []
    for index in range(30):
        seed = 18090100 + index
        rng = Random(seed)
        text = packets[index % len(packets)]["crib"]
        n, a = 83, 27
        sites = list(bank("no-adjacent", seed)) if index % 2 else [n * x // a for x in range(a)]
        reset = rng.sample(range(n), n)
        moves = [proposal("W6", x, rng) for x in range(a)]
        ciphertext = physical(text, reset, moves, sites)
        doubles = sum(p == q for body in ciphertext for p, q in zip(body, body[1:]))
        free_doubles += doubles == 0
        packet = dict(n=n, a=a, sites=sites, names=[], moves=[[0, list(range(n))]],
                      crib=text, ciphertext=ciphertext)
        check = replay(packet, dict(q=reset, T=moves, plaintext=text))
        case = case_from(packet)
        paths = extract(case)
        planted = signature(moves, n)
        supports = [{p for p, old in enumerate(row) if p != old} for row in moves]
        assert admissible(paths, supports, planted, n)
        with SupportSAT(case, paths, 6) as sat:
            assert sat.solve(sorted(planted))
        counts["clauses_checked"] += len(paths.clauses)
        counts["short_routes_checked"] += len(paths.short)
        counts["letters_replayed"] += check["letters"]
        counts["messages_replayed"] += check["messages"]
        rows.append(dict(seed=seed, clauses=len(paths.clauses), short_routes=len(paths.short),
                         adjacent_repeats=doubles, layout="non-adjacent" if index % 2 else "floor"))
    return dict(decks=len(rows), decks_without_adjacent_repeats=free_doubles,
                hard_violations=0, **counts, runs=rows)
