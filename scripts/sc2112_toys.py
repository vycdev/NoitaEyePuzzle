"""Exhaust small sources and independent physical-key completions."""

from collections import Counter
from functools import cache
from itertools import permutations, product
from math import factorial
from random import Random

from sc2112_model import SharedOpening, new_solver
from sc2112_search import replay_pattern


@cache
def key_rows(n, readers, low, high):
    for_cards = tuple(range(n))
    permutations_in_range = [p for p in permutations(for_cards)
                             if low <= sum(i != x for i, x in enumerate(p)) <= high]
    return [(bank, pull) for letters in permutations(range(1, n), readers - 1)
            for bank in [(*letters, 0)]
            if all((site + 1) % n not in bank for site in bank)
            for pull in permutations_in_range
            if all(pull[site] != n - 1 for site in bank)]


def patterns(tree, readers, word_class):
    limit, spaces = word_class
    space = readers - 1
    for candidate in product(range(readers), repeat=len(tree.parents)):
        if any(candidate[i] == candidate[j] for i, js in enumerate(tree.siblings) for j in js):
            continue
        for path in tree.paths:
            row = [candidate[i] for i in path]
            if row[0] == space or row.count(space) < spaces:
                break
            words = "".join(" " if a == space else "L" for a in row).split(" ")
            if any(len(word) > limit or (not word and i != len(words) - 1)
                   for i, word in enumerate(words)):
                break
        else:
            yield candidate


def make_origins(tree, pattern, bank, pull, n):
    boards, origins = [], []
    for i, parent in enumerate(tree.parents):
        deck = list(range(n)) if parent < 0 else boards[parent]
        a = pattern[i]
        origins.append(deck[bank[a]])
        shift = deck[1:] + deck[:1]
        boards.append([shift[source] for source in pull] if a == len(bank) - 1 else shift)
    return origins


def relation(origins, glyphs, n):
    """Check whether the observed origin-to-glyph map extends to a reset deck."""
    by_origin, by_glyph = {}, {}
    for pos, g in zip(origins, glyphs, strict=True):
        if by_origin.setdefault(pos, g) != g or by_glyph.setdefault(g, pos) != pos:
            return 0
    return factorial(n - len(by_origin))


def run_toys(bf, check):
    rng = Random(211220261130)
    rows = []
    for test in range(12):
        check()
        reader_count = 2 + test % 2
        n = 3 + reader_count
        role = "keyed" if test < 6 else "keyless"
        fork = 2 + test % (3 if role == "keyed" else 2)
        tree = bf.Tree.build(5, 2, lambda a, b, t: t < fork)
        sizes = (2 + int(test % 4 >= 2), 3 + test % 2)
        word_class = (3, 1)
        all_patterns = list(patterns(tree, reader_count, word_class))
        keys = key_rows(n, reader_count, *sizes)
        assert keys and all_patterns
        full = [(pattern, make_origins(tree, pattern, bank, pull, n))
                for pattern in all_patterns for bank, pull in keys]
        planted, origin = rng.choice(full)
        q = rng.sample(range(n), n)
        source = [q[i] for i in origin]
        glyphs = source.copy()
        if role == "keyless":
            # The crossed return requires a touch on both sides of one fork.
            # The two different fork glyphs cannot both use the space site.
            left, right = tree.paths
            glyphs[left[fork + 1]] = glyphs[right[fork]]
            glyphs[right[fork + 1]] = glyphs[left[fork]]
            for path in tree.paths:
                for t in range(fork + 2, len(path)):
                    if glyphs[path[t]] == glyphs[path[t - 1]]:
                        glyphs[path[t]] = (glyphs[path[t]] + 1) % n
        counts = [(p, relation(o, glyphs, n)) for p, o in full]
        expected = sum(c for _, c in counts)
        assert (expected > 0) == (role == "keyed")
        totals = Counter()
        with new_solver() as sat:
            model = SharedOpening(tree, glyphs, n, reader_count, sizes, word_class, sat, check)
            for k in range(len(tree.parents) + 1):
                prefix = planted[:k]
                extensions = {p for p in all_patterns if bf.canonical(p[:k], reader_count - 1)
                              == bf.canonical(prefix, reader_count - 1)}
                brute = sum(c for p, c in counts if p in extensions)
                found, witness = model.solve(model.pattern_assumptions(prefix))
                assert found == (brute > 0), (test, prefix, brute, found)
                if witness is not None:
                    replay_pattern(tree, glyphs, witness, sizes, word_class)
                    assert bf.canonical(witness["pattern"][:k], reader_count - 1) == bf.canonical(
                        prefix, reader_count - 1)
                totals["satisfiable" if found else "unsatisfiable"] += 1
        rows.append(dict(toy=test + 1, role=role, n=n, reader_count=reader_count, fork=fork,
                         glyphs=glyphs, sizes=sizes, word_class=word_class, seed_prefix=planted,
                         complete_key_and_pattern_witnesses=expected, bank_and_move_rows=len(keys),
                         patterns=len(all_patterns), exhaustive_origins=len(full), verdicts=dict(totals)))
    return rows
