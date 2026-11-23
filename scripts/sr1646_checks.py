"""Independent literal deck enumeration and controls for the row projection."""
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations
import random

from ct1616_proof import require
from rp1644_windows import returns
from sr1646_projection import ARMS, Projection, checked, verify


@cache
def literal_rows(n, cap):
    return tuple(p for p in permutations(range(n))
                 if cap is None or sum(s != v for s, v in enumerate(p)) <= cap)


def literal(problem, arm, active, check):
    """Enumerate whole post-advance gather tables and all root deck layouts.

    Anonymous cards can be relabeled independently at each node. They are
    carried by the literal update, then forgotten for the next edge.
    """
    shared, cap = ARMS[arm]
    n, k = problem.n, len(problem.glyphs)
    slots = {g: i for i, g in enumerate(problem.glyphs)}
    observed = defaultdict(set)
    for node, glyph in problem.observations:
        observed[node].add(slots[glyph])
    adj = defaultdict(set)
    for label, pairs in problem.guards:
        if label in active:
            for u, v in pairs:
                adj[u].add(v)
                adj[v].add(u)
    components = {}
    for edge in adj:
        found, stack = set(), [edge]
        while stack:
            at = stack.pop()
            if at not in found:
                found.add(at)
                stack.extend(adj[at] - found)
        components[edge] = min(found)

    # Memoized signed feasibility. Roots without a connecting selected edge
    # have independent site layouts, even at different absolute depths.
    parents = {child: (parent, glyph) for parent, child, glyph in problem.edges}
    parents_used = [tuple(sorted({p for p, c, _ in problem.edges if p < i <= c}))
                    for i in range(len(problem.depths) + 1)]
    live_groups = [tuple(sorted({g for c, g in components.items() if c >= i}))
                   for i in range(len(problem.depths) + 1)]

    def fits(node, deck):
        return observed[node] <= {deck[r] for r in problem.readers}

    def anonymous(deck):
        fillers = iter(range(k, n))
        return tuple(next(fillers) if g >= k else g for g in deck)

    roots = literal_rows(n, None)
    rows = literal_rows(n, cap)

    @cache
    def extend(node, live_decks, reader_choices, row_choices):
        if node == len(problem.depths):
            return True
        check()
        decks = dict(zip(parents_used[node], live_decks, strict=True))
        readers = dict(reader_choices)
        chosen = dict(row_choices)
        if node in parents:
            parent, glyph = parents[node]
            deck = decks[parent]
            group = components.get(node)
            if group is not None:
                site = deck.index(slots[glyph])
                if group in readers and readers[group] != site:
                    return False
                readers[group] = site
            advanced = deck[1:] + deck[:1]
            candidates = (chosen[group],) if shared and group in chosen else rows
            for row in candidates:
                outgoing = tuple(advanced[q] for q in row)
                if not fits(node, outgoing):
                    continue
                decks[node] = anonymous(outgoing)
                if shared and group is not None:
                    chosen[group] = row
                state = tuple(decks[p] for p in parents_used[node + 1])
                next_readers = tuple((g, readers[g]) for g in live_groups[node + 1] if g in readers)
                next_rows = tuple((g, chosen[g]) for g in live_groups[node + 1] if g in chosen)
                if extend(node + 1, state, next_readers, next_rows):
                    return True
        else:
            for root in roots:
                if anonymous(root) != root or not fits(node, root):
                    continue
                decks[node] = root
                state = tuple(decks[p] for p in parents_used[node + 1])
                if extend(node + 1, state, reader_choices, row_choices):
                    return True
        return False

    verdict = extend(0, (), (), ())
    return verdict, extend.cache_info().misses


def strict(check):
    """Two returns at each use. A common row must keep three bank sites."""
    from tr1611_packets import encrypt

    n, readers = 8, (0, 2, 4, 6)
    copies = ((1, 2), (1, 3))
    words = [[0, 1], [0, 2], [1], [2], [3],
             [3, 3, 0, 1], [3, 3, 0, 3], [3, 3, 1], [3, 3, 2], [3, 3, 3]]
    reset = list(range(n))
    pure = [(s + 1) % n for s in range(n)]
    wide = pure[:]
    for letter in range(1, len(readers)):
        even = readers[letter]
        wide[even - 1], wide[even] = wide[even], wide[even - 1]
    pulls = [wide, pure, pure, pure]
    cipher = encrypt(words, reset, pulls, readers)
    require(all(row[r] != readers[a] for a, row in enumerate(pulls) for r in readers),
            "Strict example's rows can emit doubles")
    first, second = (), tuple(cipher[5][:2])
    chosen = [(*parent, g) for parent in (first, second) for g in sorted({
        row[len(parent)] for row in cipher if tuple(row[:len(parent)]) == parent
        and len(row) > len(parent)
    })]
    prefixes = sorted({p for edge in chosen for p in (edge, edge[:-1])}, key=lambda x: (len(x), x))
    ids = {p: i for i, p in enumerate(prefixes)}
    edges = tuple(sorted((ids[p[:-1]], ids[p], p[-1]) for p in chosen))
    observed = frozenset((ids[tuple(row[:d])], g) for row in cipher for d, g in enumerate(row)
                         if tuple(row[:d]) in ids)
    guards = tuple((f"letter-{a}", ((ids[(cipher[(0, 2, 3, 4)[a]][0],)],
                                    ids[tuple(cipher[(5, 7, 8, 9)[a]][:3])]),))
                   for a in range(4))
    p = Projection(n, readers, tuple(map(len, prefixes)), edges, tuple(range(n)), observed, guards)
    active = {name for name, _ in guards}
    tests = {}
    for arm, guards_in_use in (*[(arm, active) for arm in ARMS], ("shared_four", active - {"letter-0"})):
        key = arm if guards_in_use == active else "retracted"
        result = checked(p, arm, guards_in_use, check)
        require(result["status"] == ("UNSAT" if key == "shared_four" else "SAT"),
                f"Strict verdict or retraction failed in {key}: {result['status']}")
        tests[key] = dict(active=sorted(guards_in_use), verdict=result)

    # Independent strict refutation. Across these two edges the side-reader
    # ties identify the source sites of the three returning letters. A gather
    # row must send all three distinct even reader sites back to even sites.
    require(set().union(*map(set, copies)) == {1, 2, 3}, "Wrong strict return demand")
    require(cipher[0][-1] == cipher[2][0] and cipher[1][-1] == cipher[3][0]
            and cipher[5][-1] == cipher[7][2] and cipher[6][-1] == cipher[9][2],
            "Literal ciphertext lacks the four claimed returns")
    rows = literal_rows(n, 4)
    peak = max(sum(((row[r] + 1) % n) in readers for r in readers) for row in rows)
    require(peak == 2, "Literal width-four rows do not verify the strict obstruction")
    return dict(n=n, readers=readers, reset=reset, physical_pulls=pulls, synthetic_letters=words,
                ciphertext=cipher, prefixes=prefixes, projection=export(p), verdicts=tests,
                literal_width_four_rows=len(rows), max_reader_returns=peak,
                required_distinct_reader_returns=3)


def export(p):
    return dict(n=p.n, readers=p.readers, depths=p.depths, edges=p.edges, glyphs=p.glyphs,
                observations=sorted(p.observations), guards=p.guards)


def abstract(row):
    return Projection(row["n"], tuple(row["readers"]), tuple(row["depths"]),
                      tuple(map(tuple, row["edges"])), tuple(row["glyphs"]),
                      frozenset(map(tuple, row["observations"])),
                      tuple((label, tuple(map(tuple, pairs))) for label, pairs in row["guards"]))


def varied(check):
    rng = random.Random(1646990021)
    cases = []
    counts = Counter()
    for i in range(64):
        check()
        n = 3 + i % 3
        k = n - (i // 3) % 2
        readers = (0, n - 2)
        if len(set(readers)) != 2:
            readers = (0, 1)
        # Edges 1/3 meet at root 0 and child 1. Edge 5 can connect
        # them to the second component's different absolute clock.
        depths = (i % n, i % n + 1, i % n + 1, i % n + 2, 1, 2)
        graph = ((0, 1), (0, 2), (1, 3), (4, 5))
        es = []
        for a, b in graph:
            g = (es[0][2] + 1) % k if b == 2 else rng.randrange(k)
            es.append((a, b, g))
        obs = {(a, g) for a, _, g in es}
        for node in range(len(depths)):
            if i % 2:
                for g in rng.sample(range(k), 1 + (i + node) % 2):
                    if sum(a == node for a, _ in obs) < len(readers):
                        obs.add((node, g))
        guards = (("first", ((1, 3),)), ("second", ((3, 5),) if i % 2 else ((2, 5),)))
        p = Projection(n, readers, depths, tuple(es), tuple(range(k)), frozenset(obs), guards)
        records = {}
        for active in ({"first", "second"}, {"second"}, set()):
            want = set(active)
            for arm in ARMS:
                result = checked(p, arm, want, check)
                finite, visits = literal(p, arm, want, check)
                require(result["status"] == ("SAT" if finite else "UNSAT"), "Literal deck parity failure")
                counts[result["status"]] += 1
                counts["literal_states"] += visits
                records[arm + "/" + "+".join(sorted(active))] = dict(
                    status=result["status"], visits=visits, check=result["checked"])
        cases.append(dict(problem=export(p), comparisons=records))
    require(counts["SAT"] and counts["UNSAT"], "Tiny parity needs witnesses and refutations")
    return dict(counts=dict(counts), cases=cases)
