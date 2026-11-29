"""Uniform directed Euler trails with the original opening and pair multiset."""

from collections import Counter, defaultdict
from itertools import pairwise, permutations, product
from random import Random

from cz1759_model import prefix_lengths


class Trail:
    """Sample an Euler walk by choosing its last-exit tree, then the exit orders."""

    def __init__(self, original, prefix_length):
        assert 1 <= prefix_length <= len(original)
        self.start = original[prefix_length-1]
        self.end = original[-1]
        self.prefix = original[:prefix_length-1]
        self.edges = list(pairwise(original[prefix_length-1:]))
        self.exits = defaultdict(list)
        for edge, (left, _) in enumerate(self.edges):
            self.exits[left].append(edge)
        self.pairs = Counter(pairwise(original))
        self.glyph_counts = Counter(original)
        self.length = len(original)

    def last_exits(self, rng, check):
        # Directed Wilson walks with each labeled outgoing edge equiprobable.
        # With the sink fixed, all last-exit trees have the same product of
        # 1/outdegree factors. Last visits encode the loop-erased trajectory.
        rooted = {self.end}
        tree = {}
        for start in self.exits:
            node = start
            visited = {}
            steps = 0
            while node not in rooted:
                if steps % 1024 == 0:
                    check()
                edge = rng.choice(self.exits[node])
                visited[node] = edge
                node = self.edges[edge][1]
                steps += 1
            node = start
            while node not in rooted:
                rooted.add(node)
                edge = visited[node]
                tree[node] = edge
                node = self.edges[edge][1]
        return tree

    def follow(self, exits):
        position = self.start
        result = [*self.prefix, position]
        for _ in self.edges:
            edge = next(exits[position])
            position = self.edges[edge][1]
            result.append(position)
        assert position == self.end
        assert len(result) == self.length and Counter(pairwise(result)) == self.pairs
        assert Counter(result) == self.glyph_counts
        return result

    def draw(self, rng, check):
        last = self.last_exits(rng, check)
        orders = {}
        for node, edges in self.exits.items():
            if node == self.end:
                order = edges.copy()
                rng.shuffle(order)
            else:
                final = last[node]
                order = [edge for edge in edges if edge != final]
                rng.shuffle(order)
                order.append(final)
            orders[node] = iter(order)
        return self.follow(orders)


class OpeningTrails:
    def __init__(self, glyphs, forks):
        self.forks = list(map(tuple, forks))
        assert prefix_lengths(glyphs) == self.forks
        assert all(a != b for body in glyphs for a, b in pairwise(body))
        # Keep the deepest common prefix of each body. Preserve each fork's
        # first inequality as well, by joint rejection without fixing new glyphs.
        self.depths = [max([1, *(d for i, j, d in self.forks if body in (i, j))])
                       for body in range(len(glyphs))]
        self.trails = [Trail(row, depth) for row, depth in zip(glyphs, self.depths, strict=True)]
        self.glyphs = glyphs

    def draw(self, seed, check):
        rng = Random(seed)
        for attempt in range(10000):
            check()
            packet = [trail.draw(rng, check) for trail in self.trails]
            for before, after, keep in zip(self.glyphs, packet, self.depths, strict=True):
                assert before[:keep] == after[:keep]
            if prefix_lengths(packet) == self.forks:
                return packet, attempt
        raise RuntimeError('Exact opening-fork rejection limit (10,000 joint trails)')


def brute_force(trail):
    """Independently exhaust every labeled edge trail and tally vertex words."""
    out = Counter()

    def visit(path, used):
        if len(used) == len(trail.edges):
            assert path[-1] == trail.end
            out[tuple(trail.prefix + path)] += 1
            return
        for edge, (u, v) in enumerate(trail.edges):
            if u == path[-1] and edge not in used:
                visit(path+[v], used | {edge})

    visit([trail.start], set())
    return out


def enumerate_tree_orders(trail):
    """Exhaust the constructive sampler's finite tree/order decomposition."""
    nodes = list(trail.exits)
    sources = [node for node in nodes if node != trail.end]
    out = Counter()
    trees = 0
    for choices in product(*(trail.exits[node] for node in sources)):
        last = dict(zip(sources, choices, strict=True))

        def reaches_sink(node):
            visited = set()
            while node != trail.end:
                if node in visited:
                    return False
                visited.add(node)
                node = trail.edges[last[node]][1]
            return True

        if not all(reaches_sink(node) for node in sources):
            continue
        trees += 1
        orders = []
        for node in nodes:
            final = (last[node],) if node in last else ()
            orders.append([p+final for p in permutations(e for e in trail.exits[node] if e not in final)])
        for order in product(*orders):
            word = trail.follow({node: iter(edges) for node, edges in zip(nodes, order, strict=True)})
            out[tuple(word)] += 1
    return out, trees


def toy_checks(check):
    cases = [([0, 1],1), ([0, 1, 0, 1, 0],1), ([0, 1, 2, 0, 2, 1, 0],1),
             ([0, 1, 0, 2, 1, 0, 1, 2],1), ([0, 1, 2, 1, 0, 3, 1, 2, 0],3),
             ([0, 1, 0, 1, 2, 1, 3, 1],2), ([0, 1, 0, 2, 3, 2, 3],1)]
    rng = Random(205220261129)
    outcomes = []
    for glyphs, depth in cases:
        check()
        trail = Trail(glyphs, depth)
        exhaustive = brute_force(trail)
        reconstructed, trees = enumerate_tree_orders(trail)
        assert exhaustive == reconstructed and len(set(exhaustive.values())) == 1
        draws = Counter(tuple(trail.draw(rng, check)) for _ in range(4096))
        assert set(draws) == set(exhaustive)
        n = sum(exhaustive.values())
        variation = sum(abs(draws[k]/4096 - v/n) for k, v in exhaustive.items()) / 2
        assert variation < 0.07
        outcomes.append(dict(original=glyphs, kept=depth, last_exit_trees=trees, words=len(exhaustive),
                             labeled_trails=n, samples=4096, total_variation=variation))

    rows = [[0, 1, 2, 1, 3, 1, 2, 3], [0, 1, 3, 1, 2, 1, 3, 2]]
    joint = OpeningTrails(rows, [(0, 1, 2)])
    expected = {(a, b) for a, b in product(*(brute_force(trail) for trail in joint.trails))
                if prefix_lengths([a, b]) == joint.forks}
    generated = set()
    rejections = 0
    for _ in range(4096):
        packet, retry = joint.draw(rng.getrandbits(128), check)
        generated.add(tuple(map(tuple, packet)))
        rejections += retry
    assert rejections > 0 and expected == generated
    return dict(independent_brute_force=outcomes, joint_fork_support=len(expected),
                joint_draws=4096, joint_rejections=rejections)
