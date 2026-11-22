"""First-encounter short-return windows for the Noita card puzzle."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations

from ct1616_proof import raw_from_cipher, require
from etl1643_paths import Paths, witness


@dataclass(frozen=True)
class Return:
    glyph: int
    left: int
    right: int
    encounter: tuple
    mask: int
    incompatible: bool


@dataclass(frozen=True)
class Positions:
    n: int
    nodes: tuple
    edges: tuple
    glyphs: tuple
    observations: dict  # (node, glyph) -> allowed phases


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def returns(cipher, n, readers, cutoff):
    # An observation's first encounter is the ID of the edge that emits it.
    incoming, depths, ancestors = [None], [0], [0]
    edge_ids, sightings = {}, defaultdict(list)
    for row in cipher:
        node = 0
        for glyph in row:
            key = node, glyph
            if key not in edge_ids:
                child = len(incoming)
                edge_ids[key] = child
                incoming.append(key)
                depths.append(depths[node] + 1)
                ancestors.append(ancestors[node] | (1 << child))
                sightings[glyph].append((node, child))
            node = edge_ids[key]

    banks = [frozenset((r + d) % n for r in readers) for d in range(n)]
    paths = []
    for glyph, seen in sightings.items():
        for (a, first), (b, second) in combinations(seen, 2):
            mask = ancestors[a] ^ ancestors[b]
            if mask.bit_count() <= cutoff:
                conflict = banks[depths[a] % n].isdisjoint(banks[depths[b] % n])
                paths.append(Return(glyph, a, b, (second, first), mask, conflict))
    return incoming, sorted(paths, key=lambda p: p.encounter)


def covers(path, mask, glyphs):
    return path.glyph in glyphs and path.mask & mask == path.mask


def select(incoming, paths, max_edges=64, max_glyphs=8, max_windows=3):
    """Seed at concentrated return paths. Add whole connected paths only."""
    windows = []
    covered = set()
    for _ in range(max_windows):
        remaining = [p for p in paths if p not in covered]
        if not remaining:
            break
        focus = [p for p in remaining if p.incompatible] or remaining
        at_edge = defaultdict(set)
        for p in focus:
            for edge in bits(p.mask):
                at_edge[edge].add(p.glyph)
        seed = min(at_edge, key=lambda e: (-len(at_edge[e]), e))
        start = min((p for p in focus if p.mask & (1 << seed)),
                    key=lambda p: (p.mask.bit_count(), p.encounter))

        mask, glyphs = start.mask, [start.glyph]
        while True:
            nodes = {e for e in bits(mask)}
            nodes.update(incoming[e][0] for e in bits(mask))
            options = []
            for p in remaining:
                union = mask | p.mask
                if (covers(p, mask, glyphs) or union.bit_count() > max_edges
                        or (p.glyph not in glyphs and len(glyphs) == max_glyphs)):
                    continue
                if not any(e in nodes or incoming[e][0] in nodes for e in bits(p.mask)):
                    continue
                overlap = (p.mask & mask).bit_count()
                options.append(((not p.incompatible, -overlap,
                                 union.bit_count() - mask.bit_count(), p.encounter), p))
            if not options:
                break
            _, chosen = min(options)
            mask |= chosen.mask
            if chosen.glyph not in glyphs:
                glyphs.append(chosen.glyph)

        included = {p for p in paths if covers(p, mask, glyphs)}
        covered.update(included)
        windows.append(dict(edges=list(bits(mask)), glyphs=glyphs, seed_edge=seed,
                            returns=len(included), incompatible=sum(p.incompatible for p in included)))
    return windows, dict(
        total_edges=len(incoming) - 1,
        selected_distinct_edges=len({edge for window in windows for edge in window["edges"]}),
        window_count=len(windows), returns=len(paths), covered_returns=len(covered),
        omitted_returns=len(paths) - len(covered), incompatible=sum(p.incompatible for p in paths),
        covered_incompatible=sum(p.incompatible for p in covered),
        omitted_incompatible=sum(p.incompatible for p in paths if p not in covered))


class PrefixReplay:
    """Independent tuple-address input for verification and the step 1643 baseline."""

    def __init__(self, cipher, n, readers, cutoff):
        self.n, self.readers = n, readers
        self.prefixes = [()]
        self.ids = {(): 0}
        self.refs = defaultdict(list)
        self.sightings = defaultdict(set)
        for body, row in enumerate(cipher):
            for depth, glyph in enumerate(row):
                prefix = tuple(row[:depth])
                child = (*prefix, glyph)
                if child not in self.ids:
                    self.ids[child] = len(self.prefixes)
                    self.prefixes.append(child)
                self.refs[prefix].append((body, depth, glyph))
                self.sightings[prefix].add(glyph)
        self.raw, incoming, self.raw_count = raw_from_cipher(cipher, n, readers, cutoff)
        require(incoming == [[self.ids[p[:-1]], p[-1]] for p in self.prefixes[1:]],
                "Independent prefix IDs disagree")

    def problem(self, window):
        edge_ids, glyphs = window["edges"], tuple(window["glyphs"])
        require(edge_ids and edge_ids == sorted(set(edge_ids))
                and all(0 < e < len(self.prefixes) for e in edge_ids),
                "Malformed window edges")
        require(glyphs and len(glyphs) == len(set(glyphs)), "Malformed tracked glyphs")
        edges = tuple((self.ids[self.prefixes[e][:-1]], e) for e in edge_ids)
        nodes = tuple(sorted({v for pair in edges for v in pair}))
        require(len(nodes) == len(edges) + 1, "Window must be a connected tree")
        seen = {}
        for node in nodes:
            prefix = self.prefixes[node]
            domain = frozenset((r + len(prefix)) % self.n for r in self.readers)
            for glyph in glyphs:
                if glyph in self.sightings[prefix]:
                    seen[node, glyph] = domain
        return Positions(self.n, nodes, edges, glyphs, seen)

    def baseline(self, window, paths):
        edge_set, glyphs = set(window["edges"]), set(window["glyphs"])
        mask = sum(1 << e for e in edge_set)
        independent = Paths.build((g, path) for g, family in self.raw.items() if g in glyphs
                                  for path in family if path <= edge_set)
        expected = Paths.build((p.glyph, bits(p.mask)) for p in paths
                               if p.incompatible and covers(p, mask, glyphs))
        require(independent == expected, "Scoped 1643 reconstruction disagrees")
        candidate = set()
        for p in paths:
            if p.incompatible and covers(p, mask, glyphs):
                edge = max((p.left, p.right), key=lambda e: (len(self.prefixes[e]), -e))
                require(p.mask & (1 << edge), "Endpoint charge outside its return")
                candidate.add((edge, p.glyph))
        checked = witness(independent, [list(row) for row in sorted(candidate)], 4)
        return dict(status="SAT", clauses=len(independent.clauses),
                    witness=sorted(candidate), **checked)

    def addresses(self, window, names):
        problem = self.problem(window)
        return [
            dict(node=node, prefix=list(self.prefixes[node]), depth=len(self.prefixes[node]),
                 sightings=[dict(body=names[b], depth=d, glyph=g) for b, d, g
                            in self.refs[self.prefixes[node]] if g in problem.glyphs],
                 edge_addresses=[dict(body=names[b], depth=d, glyph=g) for b, d, g
                                 in self.refs[self.prefixes[node][:-1]]
                                 if self.prefixes[node] and g == self.prefixes[node][-1]])
            for node in problem.nodes
        ]
