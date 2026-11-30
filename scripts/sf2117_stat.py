"""Second-mover support clauses from one clock on either side of a fork."""

from itertools import combinations, pairwise
from math import comb

WIDTHS = tuple(range(4, 13))


def fork_nodes(forks, body_count):
    depths = {(i, j): d for i, j, d in forks}

    def depth(i, j):
        return depths[min(i, j), max(i, j)] if i != j else float("inf")

    for t in sorted(set(depths.values())):
        for rep in range(body_count):
            parent = [i for i in range(body_count) if depth(rep, i) >= t]
            if rep != parent[0]:
                continue
            children = []
            while parent:
                same = [i for i in parent if depth(parent[0], i) > t]
                children.append(same)
                parent = [i for i in parent if i not in same]
            if len(children) > 1:
                yield t, children


def support_count(n, widths, required=0):
    return sum(comb(n - required, size - required)
               for size in widths if required <= size <= n)


def clause_count(n, widths, a, b):
    """Count subsets satisfying A ⊆ support or B ⊆ support."""
    return (support_count(n, widths, len(a)) + support_count(n, widths, len(b))
            - support_count(n, widths, len(a | b)))


def score(bodies, forks, n=83, widths=WIDTHS):
    """Use glyph equality only. Each footprint is local to the named fork."""
    assert all(a != b for body in bodies for a, b in pairwise(body))
    for i, j, t in forks:
        assert bodies[i][:t] == bodies[j][:t] and bodies[i][t] != bodies[j][t]

    nodes, clauses, contradictions = [], [], []
    for t, children in fork_nodes(forks, len(bodies)):
        letters = {bodies[child[0]][t] for child in children}
        forced = []
        for child in children:
            hits = [(i, bodies[i][t + 1]) for i in child
                    if t + 1 < len(bodies[i]) and bodies[i][t + 1] in letters]
            if hits:
                forced.append(dict(bodies=child, glyphs=sorted({g for _, g in hits}), reads=hits))
        nodes.append(dict(clock=t + 1, forced_branches=len(forced), children=children))
        if len(forced) > 2:
            contradictions.append(t + 1)
        if len(forced) == 2:
            a, b = (set(entry["glyphs"]) for entry in forced)
            width = clause_count(n, widths, a, b)
            clauses.append(dict(clock=t + 1, branches=forced, candidates=width))

    total = support_count(n, widths)
    confident = bool(clauses) and not contradictions
    best_width = min(clause["candidates"] for clause in clauses) if confident else total
    return dict(confident=confident, candidates=best_width, unrestricted=total,
                clauses=clauses, incompatible_clocks=contradictions, forks=nodes)


def toy():
    """Hand solution uses slots 3→6 and 3→8 at an 83-card three-way fork."""
    n = 83
    sites = list(range(0, 54, 2))
    space, second = 0, 1

    def pull(swaps):
        row = list(range(n))
        for a, b in swaps:
            row[a], row[b] = row[b], row[a]
        return row

    rows = {space: pull([(3, 6), *[(i, i + 1) for i in range(64, 78, 2)]]),
            second: pull([(3, 8), (60, 61)])}
    plain = [[2, space, 3], [2, second, 4], [2, 2, space]]
    predicted = [[4, 1, 5], [4, 3, 5], [4, 5, 2]]
    glyphs = []
    assert not set((p - 1) % n for p in sites) & set(sites)
    for a, row in rows.items():
        assert all(row[p] != (sites[a] - 1) % n for p in sites)
    for text in plain:
        deck = list(range(n))
        body = []
        for a in text:
            body.append(deck[sites[a]])
            deck = deck[1:] + deck[:1]
            if a in rows:
                deck = [deck[p] for p in rows[a]]
        glyphs.append(body)
    assert glyphs == predicted
    observed = score(glyphs, [(0, 1, 1), (0, 2, 1), (1, 2, 1)])
    assert observed["confident"] and len(observed["clauses"]) == 1
    clause = observed["clauses"][0]
    assert clause["clock"] == 2 and [r["glyphs"] for r in clause["branches"]] == [[5], [5]]
    assert rows[space][3] != 3 and rows[second][3] != 3

    tiny_subsets = [set(subset) for size in (2, 3, 4)
                    for subset in combinations(range(9), size)]
    count_checks = 0
    for x in range(1, 16):
        for y in range(1, 16):
            a = {p for p in range(4) if x & (1 << p)}
            b = {p for p in range(4) if y & (1 << p)}
            assert clause_count(9, (2, 3, 4), a, b) == sum(
                a <= support or b <= support for support in tiny_subsets)
            count_checks += 1
    return dict(n=n, plain=plain, glyphs=glyphs, deck="identity", reader_sites=sites,
                space_support=[p for p, src in enumerate(rows[space]) if p != src],
                second_support=[p for p, src in enumerate(rows[second]) if p != src],
                row_swaps={"space": [[3, 6], *[[i, i + 1] for i in range(64, 78, 2)]],
                           "second": [[3, 8], [60, 61]]},
                first_fire=[None, 2, None], required_advanced_slot=3,
                output=observed, support_count_brute_checks=count_checks)
