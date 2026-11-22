"""Guarded copy-chart closure for the Noita Eye puzzle, in deck coordinates."""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from itertools import combinations

from cc1618_cycles import Branch, Budget, complete, inverse_word, reduce_word, signature, split_chart


CARDS = 83
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
EDITS = ((6, 70), (7, 83))
ANCHORS = (((0, 28), (2, 33)), ((1, 28), (2, 33)))
MAX_DEPTH = 4
MAX_LINKS = 250_000
MAX_PORTS = 15_000


@dataclass(frozen=True, order=True)
class Run:
    left: tuple
    right: tuple
    length: int
    mask: tuple

    @classmethod
    def dense(cls, left, right, length):
        return cls(left, right, length, tuple(range(length)))

    def at(self, offset):
        return tuple((b, p + offset) for b, p in (self.left, self.right))

    def shifted(self, bodies):
        i, s = self.left
        j, t = self.right
        return Run((i + bodies, s), (j + bodies, t), self.length, self.mask)


def retained(windows, edits):
    """An edit releases candidate-window incidences; fixed background stands."""
    holes = set(edits)
    return tuple(sorted({(a, b) for run in windows for k in range(run.length)
                         for a, b in [run.at(k)] if not holes.intersection((a, b))}))


def aligned_runs(branch):
    classes = defaultdict(list)
    for cell in sorted(branch.parent):
        classes[branch.root(cell)].append(cell)
    pairs = {pair for group in classes.values() for pair in combinations(group, 2)}
    runs = []
    for (i, s), (j, t) in sorted(pairs):
        if ((i, s - 1), (j, t - 1)) in pairs:
            continue
        k = 1
        while ((i, s + k), (j, t + k)) in pairs:
            k += 1
        runs.append(Run.dense((i, s), (j, t), k))
    return tuple(runs)


def cyclic_core(word):
    while len(word) > 1 and word[0] == -word[-1]:
        word = word[1:-1]
    return word


def core_profile(word):
    """Alias pattern and signs, canonical under rotation and inversion."""
    core = cyclic_core(reduce_word(word))

    def relabel(candidate):
        classes = {}
        return tuple(classes.setdefault(abs(x), len(classes) + 1) * (1 if x > 0 else -1)
                     for x in candidate)

    return min((relabel(w[i:] + w[:i])
                for w in (core, inverse_word(core)) for i in range(len(w))), default=())


def paths_from(graph, start, depth=MAX_DEPTH):
    """Canonical shortest simple paths. Parents refer only to original links."""
    parents = {start: None}
    queue = deque([(start, 0)])
    while queue:
        here, steps = queue.popleft()
        if steps >= depth:
            continue
        for nxt in sorted(graph.get(here, ())):
            if nxt not in parents:
                parents[nxt] = here
                queue.append((nxt, steps + 1))
    return parents


def path_to(parents, target):
    nodes = [target]
    while parents[nodes[-1]] is not None:
        nodes.append(parents[nodes[-1]])
    return tuple(reversed(nodes))


def transport(branch, left, right):
    word = branch.word(left, right)
    canonical = min(word, inverse_word(word))
    return canonical, (left, right) if canonical == word else (right, left)


def catalogue(branch, runs, max_depth=MAX_DEPTH):
    """Allow a chart at any bounded reachable pair of identical state rows."""
    state_graph = defaultdict(set)
    records = defaultdict(lambda: {"direct_runs": [], "ports": set()})
    for rid, run in enumerate(runs):
        word, _ = transport(branch, run.left, run.right)
        if word:
            records[word]["direct_runs"].append(rid)
        for offset in range(run.length + 1):
            left, right = run.at(offset)
            state_graph[left].add(right)
            state_graph[right].add(left)
    ports = 0
    for left in sorted(state_graph):
        for right in sorted(paths_from(state_graph, left, max_depth)):
            if left >= right:
                continue
            word, pair = transport(branch, left, right)
            if word:
                records[word]["ports"].add(pair)
                ports += 1
                if ports > MAX_PORTS:
                    raise RuntimeError("state-pair catalogue cap")
    groups = defaultdict(list)
    for word, chart in sorted(records.items()):
        groups[signature(word)].append(dict(word=word,
                                            direct_runs=tuple(chart["direct_runs"]),
                                            ports=tuple(sorted(chart["ports"]))))
    return dict(groups)


@dataclass(frozen=True)
class CopyGraph:
    # Edge values are (run index, carried state offset, emission offset).
    links: dict

    @classmethod
    def build(cls, glyphs, runs, supports):
        links = defaultdict(dict)
        count = 0
        for rid, run in enumerate(runs):
            for offset in run.mask:
                a, b = run.at(offset)
                if supports.prefix[a[0]][a[1]] != supports.prefix[b[0]][b[1]]:
                    raise ValueError("observation without a literal-copy guard")
            assert all(supports.prefix[a[0]][a[1]] == supports.prefix[b[0]][b[1]]
                       for k in range(run.length) for a, b in [run.at(k)])
            count += 2 * len(run.mask) * (run.length + 1)
            if count > MAX_LINKS:
                raise RuntimeError("original copy-link cap")
            for observation in run.mask:
                left, right = run.at(observation)
                x, y = glyphs[left[0]][left[1]], glyphs[right[0]][right[1]]
                for carry in range(run.length + 1):
                    a, b = run.at(carry)
                    u, v = (*a, x), (*b, y)
                    origin = (rid, carry, observation)
                    links[u].setdefault(v, origin)
                    links[v].setdefault(u, origin)
        return cls(dict(links))

    def proof(self, nodes):
        return tuple((left, right, self.links[left][right])
                     for left, right in zip(nodes, nodes[1:]))

    def collision(self, max_depth=MAX_DEPTH):
        """A same-state walk equating different glyphs refutes graph injectivity."""
        for start in sorted(self.links):
            parents = paths_from(self.links, start, max_depth)
            for finish, parent in parents.items():
                if parent is not None and start[:2] == finish[:2] and start < finish:
                    return self.proof(path_to(parents, finish))
        return ()


def chart_proofs(glyphs, runs, branch, graph, entry, cards, max_depth=MAX_DEPTH):
    leaf, inferred = {}, {}
    word = entry["word"]
    for rid in entry["direct_runs"]:
        run = runs[rid]
        forward = branch.word(run.left, run.right) == word
        for k in run.mask:
            a, b = run.at(k)
            left, right = (*run.left, glyphs[a[0]][a[1]]), (*run.right, glyphs[b[0]][b[1]])
            if not forward:
                left, right = right, left
            leaf.setdefault((left[2], right[2]), ((left, right, (rid, 0, k)),))
    for left, right in entry["ports"]:
        for glyph in range(cards):
            start = (*left, glyph)
            parents = paths_from(graph.links, start, max_depth)
            for finish in parents:
                if finish[:2] != right:
                    continue
                arrow = (glyph, finish[2])
                if arrow in leaf:
                    continue
                path = graph.proof(path_to(parents, finish))
                old = inferred.get(arrow)
                if old is None or (len(path), path) < (len(old), old):
                    inferred[arrow] = path
    return dict(word=word, direct_runs=entry["direct_runs"],
                port_count=len(entry["ports"]),
                direct=tuple((arrow, leaf[arrow]) for arrow in sorted(leaf)),
                inferred=tuple((arrow, inferred[arrow]) for arrow in sorted(inferred)))


def arrows(record, extended):
    proofs = record["direct"] + (record["inferred"] if extended else ())
    return tuple(arrow for arrow, _ in proofs)


def pooled(cards, partials):
    """Test the mandatory-cycle reserve plus its single pooled remainder."""
    charts = [split_chart(cards, a) for a in partials]
    reserve = Counter()
    for chart in charts:
        reserve |= Counter(chart.fixed_lengths)
    reserved = tuple(sorted(reserve.elements()))
    spare = cards - sum(reserved)
    result = dict(reserve=reserved, residual=spare)
    if spare < 0:
        return dict(result, status="IMPOSSIBLE", reason="RESERVE_EXCEEDS_DECK")
    lengths = tuple(sorted(reserved + ((spare,) if spare else ())))
    witnesses = []
    for i, chart in enumerate(charts):
        witness = complete(chart, lengths, Budget(100_000, 2))
        if witness is None:
            return dict(result, status="IMPOSSIBLE", reason="PATH_BLOCKS",
                        pooled_type=lengths, failed_chart=i)
        witnesses.append(witness)
    return dict(result, status="FEASIBLE", pooled_type=lengths, witnesses=witnesses)


def exposure(cards, record):
    direct = split_chart(cards, arrows(record, False))
    extended = split_chart(cards, arrows(record, True))
    return dict(direct=len(record["direct"]), inferred=len(record["inferred"]),
                ports=record["port_count"], direct_cycles=direct.fixed_lengths,
                extended_cycles=extended.fixed_lengths,
                depths=dict(sorted(Counter(len(path) for _, path in record["inferred"]).items())))


def _bin(number, edges):
    return sum(number >= edge for edge in edges)


def footprint(cards, group, runs):
    """Preserve exact metrics; compare predeclared coarse exposure bins."""
    profile = core_profile(group[0]["word"])
    rows = []
    for record in group:
        row = exposure(cards, record)
        row["mask_sizes"] = tuple(sorted(len(runs[r].mask) for r in record["direct_runs"]))
        rows.append(row)

    def size_cycles(lengths):
        return (_bin(lengths.count(1), (1, 2, 4)),
                _bin(sum(k > 1 for k in lengths), (1, 2, 4)),
                _bin(sum(k for k in lengths if k > 1), (1, 4, 8, 16)))

    bins = []
    for row in rows:
        bins.append((row["mask_sizes"], row["direct"] // 8, row["inferred"] // 8,
                     _bin(row["ports"], (1, 5, 17, 33)),
                     tuple(_bin(row["depths"].get(k, 0), (1, 5, 17))
                           for k in range(1, MAX_DEPTH + 1)),
                     size_cycles(row["direct_cycles"]), size_cycles(row["extended_cycles"])))
    return dict(transports=len(group), formal_profile=profile, charts=rows,
                match_key=(len(group), profile, tuple(sorted(bins))))


def structural_groups(groups, runs, profile):
    for core, charts in sorted(groups.items()):
        if len(charts) != 2 or core_profile(core) != profile:
            continue
        masks = sorted(tuple(sorted(len(runs[r].mask) for r in c["direct_runs"]))
                       for c in charts)
        if masks == [(4,), (28,)]:
            yield core, charts
