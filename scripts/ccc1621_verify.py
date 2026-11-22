"""Independent copy-proof and pooled-cycle verification with tiny physical oracles."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations_with_replacement, permutations, product
from random import Random
from time import monotonic

from cc1618_cycles import Branch, Capped
from ccc1621_charts import (
    CopyGraph, MAX_DEPTH, Run, arrows, catalogue, chart_proofs, paths_from, pooled,
)


class SourceAudit:
    """Rebuild source classes by flood fill and reduce words independently."""

    def __init__(self, lengths, equalities):
        cells = [(b, k) for b, n in enumerate(lengths) for k in range(n)]
        graph = {cell: set() for cell in cells}
        for left, right in equalities:
            graph[left].add(right)
            graph[right].add(left)
        self.labels = {}
        label = 0
        for cell in cells:
            if cell in self.labels:
                continue
            label += 1
            self.labels[cell] = label
            open_cells = [cell]
            while open_cells:
                for nxt in graph[open_cells.pop()] - self.labels.keys():
                    self.labels[nxt] = label
                    open_cells.append(nxt)
        self.prefix = [tuple(self.labels[b, k] for k in range(n))
                       for b, n in enumerate(lengths)]

    @staticmethod
    def reduce(tokens):
        result = []
        for tok in tokens:
            if result and result[-1] + tok == 0:
                result.pop()
            else:
                result.append(tok)
        return tuple(result)

    def word(self, left, right):
        a, p = left
        b, q = right
        return self.reduce(self.prefix[b][:q] + tuple(-x for x in self.prefix[a][:p][::-1]))

    def verify_group(self, group):
        def cyclic_variants(word):
            while len(word) > 1 and word[0] == -word[-1]:
                word = word[1:-1]
            for seq in (word, tuple(-x for x in word[::-1])):
                for i in range(len(seq)):
                    yield seq[i:] + seq[:i]

        words = [c["word"] for c in group]
        assert len(set(words)) == len(words) and all(words)
        variations = set(cyclic_variants(words[0]))
        assert all(variations.intersection(cyclic_variants(word)) for word in words[1:])
        for word in words:
            assert word < tuple(-x for x in word[::-1])


def check_path(path, runs, glyphs, supports, formal, places=None):
    """Replay each saved leaf using emission offsets and its carried state."""
    assert 1 <= len(path) <= MAX_DEPTH
    seen = {path[0][0]}
    current = path[0][0]
    reduced = ()
    reverse_steps = 0
    for left, right, origin in path:
        assert current == left and right not in seen
        seen.add(right)
        rid, carry, obs = origin
        run = runs[rid]
        i, s = run.left
        j, t = run.right
        assert 0 <= carry <= run.length and obs in run.mask
        for p in range(min(carry, obs), max(carry, obs) + 1):
            if p == run.length:
                break
            assert supports.labels[i, s + p] == supports.labels[j, t + p]
        a = (i, s + carry, glyphs[i][s + obs])
        b = (j, t + carry, glyphs[j][t + obs])
        assert (left, right) in ((a, b), (b, a))
        reverse_steps += (left, right) == (b, a)
        if places is not None:
            assert places[left[0]][left[1]][left[2]] == places[right[0]][right[1]][right[2]]
        # In a deliberately false synthetic join the formal use of the guard
        # is separate from physical validity of each copy leaf.
        reduced = formal.reduce(formal.word(left[:2], right[:2]) + reduced)
        current = right
    assert reduced == formal.word(path[0][0][:2], current[:2])
    return reverse_steps


def verify_proofs(group, runs, glyphs, supports, formal, places=None):
    formal.verify_group(group)
    counts = Counter()
    for record in group:
        used = set()
        for label in ("direct", "inferred"):
            for arrow, path in record[label]:
                assert arrow not in used
                used.add(arrow)
                counts[label] += 1
                counts["steps"] += len(path)
                counts["reversed_steps"] += check_path(path, runs, glyphs, supports, formal, places)
                start, finish = path[0][0], path[-1][1]
                assert arrow == (start[2], finish[2])
                assert formal.word(start[:2], finish[:2]) == record["word"]
                if label == "direct":
                    assert len(path) == 1 and path[0][2][1] == 0
                    assert path[0][2][0] in record["direct_runs"]
    return dict(counts)


def verify_primitives(runs, glyphs, places):
    """Exhaust the observation and carry masks independently of saved paths."""
    count = 0
    for run in runs:
        i, s = run.left
        j, t = run.right
        for k in run.mask:
            x, y = glyphs[i][s + k], glyphs[j][t + k]
            for p in range(run.length + 1):
                assert places[i][s + p][x] == places[j][t + p][y]
                count += 1
    return count


def components(n, partial):
    """Use undirected components; their edge counts distinguish paths/cycles."""
    forward = dict(partial)
    assert len(forward) == len(partial) == len(set(forward.values()))
    assert all(0 <= x < n and 0 <= y < n for x, y in partial)
    adjacent = [set() for _ in range(n)]
    for a, b in partial:
        adjacent[a].add(b)
        adjacent[b].add(a)
    closed, open_weights = Counter(), Counter()
    unseen = set(range(n))
    while unseen:
        bag = {unseen.pop()}
        boundary = list(bag)
        while boundary:
            new = adjacent[boundary.pop()] & unseen
            unseen -= new
            bag |= new
            boundary.extend(new)
        vertices, edges = len(bag), len(bag & forward.keys())
        if edges == vertices:
            closed[vertices] += 1
        else:
            assert edges == vertices - 1
            if edges:
                open_weights[vertices] += 1
    return closed, open_weights


def bin_check(capacities, weights):
    """Independent bin-first exact packing by path multiplicity."""
    capacity = tuple(sorted((v for v in capacities if v > 1), reverse=True))
    sizes = tuple(sorted(weights, reverse=True))
    born = monotonic()
    nodes = 0

    @lru_cache(None)
    def pack(b, left):
        if not any(left):
            return True
        if b == len(capacity) or sum(w * c for w, c in zip(sizes, left)) > sum(capacity[b:]):
            return False

        def choices(k, room, remaining):
            nonlocal nodes
            nodes += 1
            if nodes > 100_000 or (nodes % 128 == 1 and monotonic() - born > 2):
                raise Capped
            if k == len(sizes):
                return pack(b + 1, remaining)
            take = min(left[k], room // sizes[k])
            return any(choices(k + 1, room - m * sizes[k], remaining + (left[k] - m,))
                       for m in range(take, -1, -1))

        return choices(0, capacity[b], ())

    return pack(0, tuple(weights[w] for w in sizes))


def type_of(witness):
    assert sorted(witness) == list(range(len(witness)))
    visited, lengths = set(), []
    for a in range(len(witness)):
        if a in visited:
            continue
        n, here = 0, a
        while here not in visited:
            visited.add(here)
            n += 1
            here = witness[here]
        assert here == a
        lengths.append(n)
    return tuple(sorted(lengths))


def verify_pooled(n, partials, result):
    data = [components(n, a) for a in partials]
    reserve = {length: max(fixed[length] for fixed, _ in data)
               for length in set().union(*(set(fixed) for fixed, _ in data))}
    reserved = tuple(sorted(Counter(reserve).elements()))
    leftover = n - sum(reserved)
    assert reserved == result["reserve"] and leftover == result["residual"]
    if leftover < 0:
        assert result["status"] == "IMPOSSIBLE" and result["reason"] == "RESERVE_EXCEEDS_DECK"
        return
    lengths = tuple(sorted(reserved + ((leftover,) if leftover else ())))
    assert lengths == result["pooled_type"]
    possible = tuple(bin_check((Counter(lengths) - fixed).elements(), weights)
                     for fixed, weights in data)
    assert ("FEASIBLE" if all(possible) else "IMPOSSIBLE") == result["status"]
    if result["status"] == "IMPOSSIBLE":
        assert result["reason"] == "PATH_BLOCKS" and not possible[result["failed_chart"]]
    else:
        assert len(result["witnesses"]) == len(partials)
        for chart, witness in zip(partials, result["witnesses"]):
            assert len(witness) == n and type_of(witness) == lengths
            assert all(witness[a] == b for a, b in chart)


def check_join(n, partials):
    result = pooled(n, partials)
    verify_pooled(n, partials, result)
    return result


def tiny_cycles():
    rng = Random(1621000001)
    counts = Counter()
    for n in range(1, 7):
        index = defaultdict(set)
        for p in permutations(range(n)):
            counts["complete_permutations"] += 1
            lengths = type_of(p)
            for mask in range(1 << n):
                index[tuple((i, p[i]) for i in range(n) if mask >> i & 1)].add(lengths)
        all_types = set().union(*index.values())
        for partial, allowed in index.items():
            counts["individual_charts"] += 1
            assert check_join(n, [partial])["pooled_type"] in allowed
            fixed, weights = components(n, partial)
            for lengths in all_types:
                required = Counter(lengths)
                possible = not (fixed - required) and bin_check((required - fixed).elements(), weights)
                assert possible == (lengths in allowed)
                counts["individual_type_comparisons"] += 1
        keys = sorted(index)
        pairs = (combinations_with_replacement(keys, 2) if n <= 4 else
                 (tuple(rng.choice(keys) for _ in range(2 + k % 2)) for k in range(3000)))
        for charts in pairs:
            shared = set.intersection(*(index[partial] for partial in charts))
            result = check_join(n, charts)
            assert (result["status"] == "FEASIBLE") == bool(shared)
            if shared:
                assert result["pooled_type"] in shared
            counts["joined_comparisons"] += 1
    return dict(counts)


def tiny_state_assignments():
    """Exhaust every three-state assignment for every subgraph of eight links."""
    nodes = tuple(product(range(3), (0,), range(3)))
    at = lambda body, glyph: (body, 0, glyph)
    # Includes two ways to traverse rows, shared subpaths, and contradictory
    # independent paths to different glyphs of the same row.
    primitive = ((at(0, 0), at(1, 1)), (at(1, 1), at(2, 2)),
                 (at(0, 0), at(2, 2)), (at(0, 0), at(2, 1)),
                 (at(0, 1), at(1, 2)), (at(1, 2), at(2, 0)),
                 (at(0, 2), at(2, 1)), (at(1, 0), at(2, 1)))
    assignments = tuple(product(tuple(permutations(range(3))), repeat=3))
    counts = Counter()
    for mask in range(1 << len(primitive)):
        retained = tuple(e for k, e in enumerate(primitive) if mask >> k & 1)
        graph = defaultdict(dict)
        for i, (left, right) in enumerate(retained):
            graph[left][right] = graph[right][left] = (i, 0, 0)
        graph = CopyGraph(graph)
        valid = [deck for deck in assignments
                 if all(deck[a[0]][a[2]] == deck[b[0]][b[2]] for a, b in retained)]
        counts["state_assignments_considered"] += len(assignments)
        counts["satisfying_state_assignments"] += len(valid)
        counts["graphs"] += 1
        collision = graph.collision()
        assert bool(collision) == (not valid)
        counts["conflicting_graphs"] += bool(collision)
        for a in nodes:
            # Independent Boolean reachability by exact length expansion.
            reached, border = {a}, {a}
            for _ in range(MAX_DEPTH):
                border = {y for p, q in retained for x, y in ((p, q), (q, p)) if x in border}
                reached |= border
            assert set(paths_from(graph.links, a)) == reached
            for b in reached - {a}:
                counts["nontrivial_implied_pairs"] += 1
                for deck in valid:
                    assert deck[a[0]][a[2]] == deck[b[0]][b[2]]
                    counts["physical_implication_checks"] += 1
    return dict(counts)


def physical_places(bodies, n, readers, moves, reset):
    """Track each physical card through inverse site moves."""
    inverse_rows = [{src: dst for dst, src in enumerate(move)} for move in moves]
    places, glyphs = [], []
    initial = tuple(reset.index(g) for g in range(n))
    for body in bodies:
        row, output = [initial], []
        for a in body:
            output.append(row[-1].index(readers[a]))
            row.append(tuple(inverse_rows[a][p] for p in row[-1]))
        places.append(row)
        glyphs.append(output)
    return glyphs, places


def tiny_examples():
    n = 4
    runs = (Run((0, 1), (1, 2), 3, (0, 1)), Run((0, 1), (2, 1), 3, (2,)),
            Run((2, 1), (1, 2), 3, (2,)), Run((3, 1), (4, 2), 3, (0, 1, 2)))
    supports = [run.at(k) for run in runs for k in range(run.length)]
    supports.extend([((0, 0), (1, 0)), ((3, 0), (4, 0))])
    join = ((1, 1), (4, 1))
    formal_edges = supports + [join]
    base = [[3, 0, 1, 2], [3, 6, 0, 1, 2], [4, 0, 1, 2],
            [5, 0, 1, 2], [5, 6, 0, 1, 2]]
    lengths = list(map(len, base))
    formal = Branch(lengths, formal_edges)
    copies = Branch(lengths, supports)
    audit, support_audit = SourceAudit(lengths, formal_edges), SourceAudit(lengths, supports)
    groups = [x for x in catalogue(formal, runs).values() if len(x) == 2]
    assert len(groups) == 1
    cases = {}
    for name in ("legal", "closure_only_shared_type_impossibility"):
        bodies = [body[:] for body in base]
        if name != "legal":
            bodies[4][1] = 7
        moves = [tuple(range(n)) for _ in range(8)]
        moves[5], moves[6], moves[7] = (0, 1, 3, 2), (1, 2, 0, 3), (1, 2, 3, 0)
        glyphs, places = physical_places(bodies, n, (0, 1, 2, 0, 0, 0, 0, 0), moves, tuple(range(n)))
        graph = CopyGraph.build(glyphs, runs, copies)
        assert not graph.collision()
        proved = verify_primitives(runs, glyphs, places)
        charts = [chart_proofs(glyphs, runs, formal, graph, entry, n) for entry in groups[0]]
        proof_counts = verify_proofs(charts, runs, glyphs, support_audit, audit, places)
        exhaustive = Counter()
        for chart in charts:
            for _, path in chart["inferred"]:
                rows = sorted({cell[:2] for hop in path for cell in hop[:2]})
                for possible in product(tuple(permutations(range(n))), repeat=len(rows)):
                    exhaustive["complete_state_assignments_considered"] += 1
                    decks = dict(zip(rows, possible))
                    site = lambda cell: decks[cell[:2]][cell[2]]
                    if all(site(a) == site(b) for a, b, _ in path):
                        assert site(path[0][0]) == site(path[-1][1])
                        exhaustive["physical_implication_checks"] += 1
        direct, extended = ([arrows(c, flag) for c in charts] for flag in (False, True))
        decisions = {}
        for label, partials in (("direct", direct), ("extended", extended)):
            legal_types = [{type_of(p) for p in permutations(range(n))
                            if all(p[a] == b for a, b in partial)} for partial in partials]
            assert all(legal_types)
            result = check_join(n, partials)
            assert bool(set.intersection(*legal_types)) == (result["status"] == "FEASIBLE")
            decisions[label] = dict(result=result, individual_types=[sorted(s) for s in legal_types])
        assert decisions["direct"]["result"]["status"] == "FEASIBLE"
        assert (decisions["extended"]["result"]["status"] == "FEASIBLE") == (name == "legal")
        cases[name] = dict(copies=supports, inserted_letter_equality=join,
                           bodies=bodies, moves=moves, glyphs=glyphs,
                           mask_runs=[r.__dict__ for r in runs], charts=charts,
                           decisions=decisions, primitive_checks=proved, proofs=proof_counts,
                           exhaustive_path_audit=dict(exhaustive))
    return cases


def tiny_signed_products():
    from cc1618_cycles import signature

    words = ((1, 2, -3), (2, -3, 1), (3, -2, -1), (2, 1, 2, -3, -2))
    assert len({signature(w) for w in words}) == 1
    checks = 0
    for assignment in product(tuple(permutations(range(3))), repeat=3):
        moves = {index: dict(enumerate(row)) for index, row in enumerate(assignment, 1)}
        moves.update({-index: {b: a for a, b in row.items()}
                      for index, row in tuple(moves.items())})
        lengths = []
        for word in words:
            out = list(range(3))
            for tok in reversed(word):
                out = [moves[tok][x] for x in out]
            lengths.append(type_of(out))
        assert len(set(lengths)) == 1
        checks += len(lengths)
    return checks


def tiny():
    return dict(states=tiny_state_assignments(), cycles=tiny_cycles(), examples=tiny_examples(),
                signed_products=tiny_signed_products())
