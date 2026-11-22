"""One-update cycle types and exact partial-chart completion for the Eye puzzle."""

from collections import defaultdict
from itertools import permutations


def inverse(row):
    result = [None] * len(row)
    for site, value in enumerate(row):
        result[value] = site
    return tuple(result)


def cycles(row):
    seen = set()
    found = []
    for start in range(len(row)):
        if start in seen:
            continue
        walk = []
        site = start
        while site not in seen:
            seen.add(site)
            walk.append(site)
            site = row[site]
        assert site == start
        found.append(tuple(walk))
    return tuple(sorted(found, key=lambda cycle: (len(cycle), cycle)))


def cycle_type(row):
    return tuple(map(len, cycles(row)))


def cut_patterns():
    """On cut indices, path i goes to T(i+1) with cyclic indices."""
    patterns = defaultdict(dict)
    for k in (2, 3, 4):
        for t in permutations(range(k)):
            if any(i == x for i, x in enumerate(t)):
                continue
            successor = tuple(t[(i + 1) % k] for i in range(k))
            groups = cycles(successor)
            patterns[cycle_type(t)].setdefault(tuple(map(len, groups)), (t, groups))
    return dict(patterns)


PATTERNS = cut_patterns()


def realizes_type(lengths, perturbation_type):
    if not perturbation_type:
        return len(lengths) == 1
    return any(len(sizes) == len(lengths) and all(k <= n for k, n in zip(sizes, lengths))
               for sizes in PATTERNS[perturbation_type])


def make_site_row(lengths, reader=None):
    """Realize a permitted type, using exact-four support on the 83-card deck."""
    n = sum(lengths)
    if len(lengths) == 1 and n != 83:
        t = tuple(range(n))
        return t, tuple((site + 1) % n for site in t)
    # At full size exact-four support covers every remaining permitted type.
    kinds = ((2, 2), (4,)) if n == 83 else tuple(PATTERNS)
    for kind in kinds:
        for sizes, (on_cuts, groups) in PATTERNS[kind].items():
            if len(sizes) != len(lengths) or any(k > l for k, l in zip(sizes, lengths)):
                continue
            weights = [1] * sum(kind)
            for group, length in zip(groups, lengths):
                weights[group[0]] += length - len(group)
            cuts = [0]
            for weight in weights[:-1]:
                cuts.append(cuts[-1] + weight)
            if reader is not None:
                shift = next(s for s in range(n)
                             if (reader - 1) % n not in {(c + s) % n for c in cuts})
                cuts = [(c + shift) % n for c in cuts]
            t = list(range(n))
            for i, c in enumerate(cuts):
                t[c] = cuts[on_cuts[i]]
            return tuple(t), tuple((site + 1) % n for site in t)
    raise AssertionError(("unrealizable cycle type", lengths))


def lift_completion(glyph_row, reader=None):
    """Check a local conjugacy certificate for the completed glyph chart."""
    n = len(glyph_row)
    glyph_cycles = cycles(glyph_row)
    perturbation, site_row = make_site_row(tuple(map(len, glyph_cycles)), reader)
    deck = [None] * n
    for physical, glyphs in zip(cycles(site_row), glyph_cycles, strict=True):
        for site, glyph in zip(physical, glyphs, strict=True):
            deck[site] = glyph
    check = physical_transport(deck, perturbation)
    assert check == tuple(glyph_row)
    return dict(perturbation=perturbation, site_row=site_row, deck=deck)


def physical_transport(deck, perturbation):
    """Push each old card by the explicit inverse advance and inverse T."""
    n = len(deck)
    undo = inverse(perturbation)
    after = [None] * n
    for old_site, glyph in enumerate(deck):
        after[undo[(old_site - 1) % n]] = glyph
    result = [None] * n
    for old, new in zip(deck, after):
        result[old] = new
    return tuple(result)


def complete(n, arrows):
    """Preserve every forced cycle and join all other blocks into one cycle."""
    f, pre = {}, {}
    for a, b in arrows:
        if not (0 <= a < n and 0 <= b < n):
            raise ValueError("card outside chart universe")
        if (a in f and f[a] != b) or (b in pre and pre[b] != a):
            raise ValueError("chart is not one-to-one")
        f[a], pre[b] = b, a

    paths, closed, isolated = [], [], []
    seen = set()
    for start in range(n):
        if start in pre:
            continue
        walk = [start]
        while walk[-1] in f:
            walk.append(f[walk[-1]])
        seen.update(walk)
        if len(walk) == 1:
            isolated.append(start)
        else:
            paths.append(tuple(walk))
    for start in range(n):
        if start in seen:
            continue
        walk = [start]
        while f[walk[-1]] != start:
            walk.append(f[walk[-1]])
        seen.update(walk)
        closed.append(tuple(walk))

    blocks = paths + [(x,) for x in isolated]
    extension = dict(f)
    for first, second in zip(blocks, blocks[1:] + blocks[:1]):
        extension[first[-1]] = second[0]
    witness = tuple(extension[x] for x in range(n))
    lower = len(closed) + bool(blocks)
    assert sorted(witness) == list(range(n))
    assert all(witness[a] == b for a, b in f.items())
    assert len(cycles(witness)) == lower
    return dict(feasible=lower <= 4, min_cycles=lower, closed_cycles=closed,
                paths=paths, isolated=isolated, witness=witness,
                witness_type=cycle_type(witness))


def verify_certificate(n, arrows, cert):
    """Verify using the witness cycles and proper restriction of each witness cycle."""
    arrows = dict(arrows)
    witness = cert["witness"]
    assert len(witness) == n and set(witness) == set(range(n))
    assert all(witness[a] == b for a, b in arrows.items())
    visited = set()
    wholly_observed = []
    witness_sizes = []
    for start in range(n):
        if start in visited:
            continue
        seq = []
        i = start
        while i not in visited:
            visited.add(i)
            seq.append(i)
            i = witness[i]
        assert i == start
        witness_sizes.append(len(seq))
        if all(i in arrows for i in seq):
            wholly_observed.append(frozenset(seq))
    assert set(wholly_observed) == {frozenset(c) for c in cert["closed_cycles"]}
    blocks = cert["closed_cycles"] + cert["paths"] + [(i,) for i in cert["isolated"]]
    assert sorted(i for block in blocks for i in block) == list(range(n))
    for path in cert["paths"]:
        assert len(path) >= 2 and path[0] not in arrows.values() and path[-1] not in arrows
        assert all(arrows[a] == b for a, b in zip(path, path[1:]))
    for i in cert["isolated"]:
        assert i not in arrows and i not in arrows.values()
    low = len(wholly_observed) + (sum(map(len, wholly_observed)) < n)
    assert len(witness_sizes) == cert["min_cycles"] == low
    assert tuple(sorted(witness_sizes)) == cert["witness_type"]
    assert cert["feasible"] == (low <= 4)


def integer_partitions(n, minimum=1, max_parts=None):
    if not n:
        yield ()
    if max_parts == 0:
        return
    room = None if max_parts is None else max_parts - 1
    for first in range(minimum, n + 1):
        for rest in integer_partitions(n - first, first, room):
            yield (first, *rest)


def tiny():
    physical_count = asymmetric = partial_count = restriction_count = 0
    menu_rows = []
    for n in range(2, 8):
        physical = defaultdict(set)
        admissible = set()
        for t in permutations(range(n)):
            kind = tuple(len(c) for c in cycles(t) if len(c) > 1)
            if sum(kind) > 4:
                continue
            deck = tuple((i + 1) % n for i in reversed(range(n)))
            row = tuple((i + 1) % n for i in t)
            transport = physical_transport(deck, t)
            assert transport == tuple(deck[row[site]] for site in inverse(deck))
            asymmetric += transport != inverse(transport)
            physical[kind].add(cycle_type(transport))
            admissible.add(row)
            physical_count += 1
        partitions = tuple(integer_partitions(n))
        for kind in [(), *PATTERNS]:
            expected = {p for p in partitions if realizes_type(p, kind)}
            assert physical[kind] == expected
        physical_types = set().union(*physical.values())
        assert physical_types == {p for p in partitions if len(p) <= 4}
        menu_rows.append(dict(cards=n, physical_rows=len(admissible),
                              cycle_types=len(set().union(*physical.values()))))
        if n > 6:
            continue
        # Independent brute oracle: every full permutation induces its own restrictions.
        restrictions = {}
        for row in permutations(range(n)):
            shape = cycle_type(row)
            for mask in range(1 << n):
                key = tuple(row[i] if mask & (1 << i) else -1 for i in range(n))
                best, legal = restrictions.get(key, (n + 1, False))
                restrictions[key] = min(best, len(shape)), legal or shape in physical_types
                restriction_count += 1
        for key, (minimum, has_legal_glyph_row) in restrictions.items():
            arrows = tuple((a, b) for a, b in enumerate(key) if b >= 0)
            cert = complete(n, arrows)
            verify_certificate(n, arrows, cert)
            assert cert["min_cycles"] == minimum
            assert cert["feasible"] == has_legal_glyph_row == (minimum <= 4)
            if cert["feasible"]:
                lift_completion(cert["witness"])
            partial_count += 1
    legal_arrows = ((0, 1), (1, 0), (2, 3))
    excluded_arrows = ((0, 0), (1, 1), (2, 2), (3, 3), (4, 5))
    legal, excluded = complete(6, legal_arrows), complete(6, excluded_arrows)
    assert legal["feasible"] and excluded["min_cycles"] == 5 and not excluded["feasible"]
    for arrows in (((0, 1), (0, 2)), ((0, 1), (2, 1)), ((6, 1),)):
        try:
            complete(6, arrows)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid chart accepted")
    count83 = defaultdict(int)
    for lengths in integer_partitions(83, max_parts=4):
        count83[len(lengths)] += 1
        for reader in range(0, 81, 3):
            t, row = make_site_row(lengths, reader)
            assert cycle_type(row) == lengths
            assert sum(i != x for i, x in enumerate(t)) == 4
            assert all(row[r] != reader for r in range(0, 81, 3))
    return dict(physical_rows=physical_count, direction_asymmetric_rows=asymmetric,
                physical_menus=menu_rows, distinct_partial_charts=partial_count,
                brute_restrictions=restriction_count, rejected_malformed=3,
                type_counts83=dict(count83), legal_arrows=legal_arrows,
                legal_certificate=legal, excluded_arrows=excluded_arrows,
                excluded_certificate=excluded)
