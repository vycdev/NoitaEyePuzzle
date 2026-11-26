"""Exact single-row projection and reset-name oracle on opened practice decks."""

from bisect import bisect_left
from collections import Counter
from itertools import permutations
from math import comb, factorial
from time import process_time

from wd1806_data import legal


def inverse(row):
    result = [0] * len(row)
    for index, value in enumerate(row):
        result[value] = index
    return result


def traces(packet, held):
    """Index known segments by their pull permutation and its inverse."""
    n = packet["n"]
    out = []
    for text in packet["crib"]:
        deck = list(range(n))
        states, inverses = [], []
        for x in text:
            states.append(deck)
            inverses.append(inverse(deck))
            deck = [deck[(old + 1) % n] for old in held[x]]
        out.append((states, inverses))
    return out


def row_paths(packet, q, held, target, frames=None):
    """All first and consecutive glyph sightings constrain the one free row.

    Each path stores a starting position just after pure advance, the inert
    maps between target occurrences, and the required final position at the
    output of the last occurrence. Only segments with no target are folded.
    """
    n, sites = packet["n"], packet["sites"]
    reset = inverse(q)
    frames = traces(packet, held) if frames is None else frames
    paths = []
    for text, glyphs, (states, inv) in zip(packet["crib"], packet["ciphertext"], frames, strict=True):
        uses = [i for i, letter in enumerate(text) if letter == target]
        previous = {}
        for end, glyph in enumerate(glyphs):
            start, site = previous.get(glyph, (0, reset[glyph]))
            previous[glyph] = (end, sites[text[end]])
            first = bisect_left(uses, start)
            last = bisect_left(uses, end)
            active = uses[first:last]
            if not active:
                assert inv[end][states[start][site]] == sites[text[end]]
                continue
            initial = (inv[active[0]][states[start][site]] - 1) % n
            finish = inv[active[-1] + 1][states[end][sites[text[end]]]]
            maps = tuple(tuple((inv[second][z] - 1) % n for z in states[first + 1])
                         for first, second in zip(active, active[1:]))
            paths.append((initial, maps, finish))
    return paths


def fits(push, path):
    src, maps, finish = path
    for move in maps:
        src = move[push[src]]
    return push[src] == finish


def propagate(paths, n, width):
    """Anchor both ends until every remaining path needs at least two arcs."""
    push, pull = {}, {}

    def bind(src, dest):
        if src in push or dest in pull:
            assert push.get(src) == dest and pull.get(dest) == src
            return
        push[src], pull[dest] = dest, src

    before = -1
    while len(push) > before:
        before = len(push)
        for initial, maps, finish in paths:
            left, right = 0, len(maps)
            src, dest = initial, finish
            while left < right and src in push:
                src = maps[left][push[src]]
                left += 1
            while left < right and dest in pull:
                dest = inverse(maps[right - 1])[pull[dest]]
                right -= 1
            if left == right:
                bind(src, dest)
        forced = {i for src, dest in push.items() if src != dest for i in (src, dest)}
        assert len(forced) <= width
        if len(forced) == width:
            for i in range(n):
                if i not in forced:
                    bind(i, i)
    return push


def independent_menu_size(paths, n, width, anchored):
    """Count the full projection if all paths reduce to already pinned arcs."""
    rev = {dest: src for src, dest in anchored.items()}
    for src, maps, dest in paths:
        left, right = 0, len(maps)
        while left < right and src in anchored:
            src = maps[left][anchored[src]]
            left += 1
        while left < right and dest in rev:
            dest = inverse(maps[right - 1])[rev[dest]]
            right -= 1
        if left != right or anchored.get(src) != dest:
            return None
    forced = {i for src, dest in anchored.items() if src != dest for i in (src, dest)}
    available = n - len(forced | anchored.keys())
    count = 0
    for added in range(min(available, width - len(forced)) + 1):
        source = len(forced - anchored.keys()) + added
        common_diagonal = len(forced - anchored.keys() - rev.keys()) + added
        completions = sum((-1)**i * comb(common_diagonal, i) * factorial(source - i)
                          for i in range(common_diagonal + 1))
        count += comb(available, added) * completions
    return count


def exact_menu(paths, n, width, cap=16):
    """Return a projected SAT list, retaining a compact count if it is large."""
    from pysat.card import CardEnc, EncType
    from pysat.formula import IDPool
    from pysat.solvers import Solver

    anchored = propagate(paths, n, width)
    if len(anchored) == n:
        row = inverse([anchored[i] for i in range(n)])
        assert legal(row, 1, n, width) and all(fits(inverse(row), path) for path in paths)
        return [row], True, len(anchored), 0, 1

    forced = {i for x, y in anchored.items() if x != y for i in (x, y)}
    taken = set(anchored.values())
    free = set(range(n)) - taken
    ids = IDPool()
    with Solver(name="cadical195") as sat:
        def exactly_one(options):
            sat.add_clause(options)
            if len(options) >= 2:
                sat.append_formula(CardEnc.atmost(options, 1, vpool=ids, encoding=EncType.seqcounter))

        edges = []
        incoming = [[] for _ in range(n)]
        for src in range(n):
            targets = ({anchored[src]} if src in anchored else free - ({src} if src in forced else set()))
            edge = {dest: ids.id() for dest in sorted(targets)}
            edges.append(edge)
            exactly_one(list(edge.values()))
            for dest, literal in edge.items():
                incoming[dest].append(literal)
        for column in incoming:
            exactly_one(column)
        diag = [edge[src] for src, edge in enumerate(edges) if src in edge and src not in anchored]
        if len(diag) > width - len(forced):
            sat.append_formula(CardEnc.atmost([-lit for lit in diag], width - len(forced),
                                              vpool=ids, encoding=EncType.seqcounter))

        for src, maps, finish in set(paths):
            # Collapse fixed moves from each side before creating auxiliaries.
            start, stop = 0, len(maps)
            while start < stop and src in anchored:
                src = maps[start][anchored[src]]
                start += 1
            while start < stop and finish in taken:
                finish = inverse(maps[stop - 1])[next(i for i, d in anchored.items() if d == finish)]
                stop -= 1
            if start == stop:
                sat.add_clause([edges[src][finish]])
                continue
            layer = {src: None}
            for transform in maps[start:stop]:
                reachable = sorted({transform[d] for s in layer for d in edges[s]})
                upcoming = {d: ids.id() for d in reachable}
                exactly_one(list(upcoming.values()))
                for s, loc in layer.items():
                    for d, lit in edges[s].items():
                        sat.add_clause(([-loc] if loc else []) + [-lit, upcoming[transform[d]]])
                layer = upcoming
            for s, loc in layer.items():
                sat.add_clause([-loc, edges[s][finish]] if finish in edges[s] else [-loc])

        rows = []
        while len(rows) < cap and sat.solve():
            positive = set(v for v in sat.get_model() if v > 0)
            push = [next(d for d, lit in edge.items() if lit in positive) for edge in edges]
            row = inverse(push)
            assert legal(row, 1, n, width) and all(fits(push, path) for path in paths)
            rows.append(row)
            sat.add_clause([-edge[d] for edge, d in zip(edges, push, strict=True)])
        size = independent_menu_size(paths, n, width, anchored)
        complete = len(rows) < cap or size == cap
        if complete:
            assert size is None or size == len(rows)
            size = len(rows)
        return rows, complete, len(anchored), ids.top, size


def held_names(packet, rows):
    n, sites = packet["n"], packet["sites"]
    seen, attempts, first_unknown = {}, 0, Counter()
    for text, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        deck = list(range(n))
        for x, glyph in zip(text, glyphs, strict=True):
            site = deck[sites[x]]
            assert seen.get(site, glyph) == glyph
            seen[site] = glyph
            attempts += 1
            if x not in rows:
                first_unknown[x] += 1
                break
            deck = [deck[(old + 1) % n] for old in rows[x]]
    assert len(seen) == len(set(seen.values()))
    return seen, attempts, first_unknown


def ladder(packet, truth, width):
    from wd1806_data import replay
    start = process_time()
    q, rows = truth["q"], truth["T"]
    counts = Counter(x for text in packet["crib"] for x in text[:-1])
    freq = sorted((x for x in counts if x), key=lambda x: (-counts[x], x))
    result = {}
    assembled = [list(range(packet["n"])) for _ in rows]
    for target in freq:
        masked = rows.copy()
        masked[target] = list(range(packet["n"]))
        paths = row_paths(packet, q, masked, target)
        assert all(fits(inverse(rows[target]), path) for path in paths)
        menu, complete, pins, variables, size = exact_menu(paths, packet["n"], width)
        assembled[target] = menu[0]
        assert menu and (not complete or rows[target] in menu)
        for alt in menu[:2]:
            table = rows.copy()
            table[target] = alt
            replay(packet, dict(truth, T=table), width)
        result[target] = dict(rows_listed=len(menu), complete=complete, forced_arcs=pins,
                              observations=counts[target], path_constraints=len(paths),
                              exact_menu_size=size, variables=variables)
    names = []
    for k in [0, 2, 4, 8, 12, 16, 20, len(freq)]:
        held = {x: rows[x] for x in [0] + freq[:k]}
        observed, reads, blockers = held_names(packet, held)
        assert all(q[i] == g for i, g in observed.items())
        total_names = packet["n"] if len(observed) == packet["n"] - 1 else len(observed)
        names.append(dict(frequent_rows=min(k, len(freq)), direct_names=len(observed),
                          names=total_names, reads=reads, first_unknown_rows=dict(blockers)))
    try:
        combined = replay(packet, dict(truth, T=assembled), width)
    except AssertionError:
        combined = None
    return dict(conditional_rows=result, combined_first_choices_replay=combined, unique_used_rows=sum(s["rows_listed"] == 1 and s["complete"]
                                                               for s in result.values()),
                used_rows=len(result), reset_ladder=names, oracle_cpu_seconds=process_time() - start)


def tiny():
    """Compare projected lists and full replay on enumerable small boards."""
    from random import Random
    from fm1577_common import encrypt
    rand = Random(18060002)
    checked = 0
    for width in (2, 4, 6):
        for _ in range(12):
            n, a = 7, 3
            valid = [list(p) for p in permutations(range(n)) if legal(p, 1, n, width)]
            rows = [list(range(n)), *rand.choices(valid, k=a - 1)]
            q = rand.sample(range(n), n)
            text = [rand.choices(range(a), k=rand.randrange(8, 30)) for _ in range(3)]
            sites = rand.sample(range(n), a)
            cipher = encrypt(text, q, rows, sites)
            packet = dict(n=n, crib=text, sites=sites, ciphertext=cipher)
            for target in (1, 2):
                paths = row_paths(packet, q, rows, target)
                expected = set()
                for row in valid:
                    alt = rows.copy()
                    alt[target] = row
                    direct = encrypt(text, q, alt, sites) == cipher
                    assert direct == all(fits(inverse(row), path) for path in paths)
                    if direct:
                        expected.add(tuple(row))
                listed, complete, _, _, size = exact_menu(paths, n, width, cap=len(valid) + 1)
                assert complete and size == len(expected) and set(map(tuple, listed)) == expected
                checked += 1
    return checked
