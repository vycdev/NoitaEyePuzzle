"""Formal entrance words and finite partial-permutation cycle checks."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
import resource
import sys
from time import monotonic


def inverse_word(word):
    return tuple(-letter for letter in reversed(word))


def reduce_word(word):
    out = []
    for letter in word:
        if out and out[-1] == -letter:
            out.pop()
        else:
            out.append(letter)
    return tuple(out)


def signature(word):
    word = reduce_word(word)
    start, end = 0, len(word)
    while end - start > 1 and word[start] == -word[end - 1]:
        start += 1
        end -= 1
    core = word[start:end]
    if not core:
        return ()
    return min(w[k:] + w[:k] for w in (core, inverse_word(core)) for k in range(len(w)))


class Branch:
    """Only asserted source equalities enter the formal words."""

    def __init__(self, lengths, edges):
        self.parent = {(body, pos): (body, pos)
                       for body, length in enumerate(lengths) for pos in range(length)}
        for a, b in edges:
            left, right = sorted((self.root(tuple(a)), self.root(tuple(b))))
            self.parent[right] = left
        roots = {v: k for k, v in enumerate(sorted({self.root(v) for v in self.parent}), 1)}
        self.prefix = [[roots[self.root((body, p))] for p in range(length)]
                       for body, length in enumerate(lengths)]

    def root(self, cell):
        while self.parent[cell] != cell:
            self.parent[cell] = self.parent[self.parent[cell]]
            cell = self.parent[cell]
        return cell

    def word(self, source, target):
        i, p = source
        j, q = target
        return reduce_word(tuple(self.prefix[j][:q]) + inverse_word(self.prefix[i][:p]))


def group_charts(branch, runs):
    """Merge formal equal transports up to direction, then group their types."""
    transports = defaultdict(list)
    for run in runs:
        source, target = (run["i"], run["s"]), (run["j"], run["t"])
        word = branch.word(source, target)
        if any(branch.prefix[source[0]][source[1] + k] !=
               branch.prefix[target[0]][target[1] + k] for k in range(run["n"])):
            raise ValueError("run lacks its branch copy premise")
        key = min(word, inverse_word(word))
        arrows = [tuple(pair if word == key else pair[::-1]) for pair in run["arrows"]]
        transports[key].append((run, arrows))
    groups = defaultdict(list)
    for word, copies in sorted(transports.items()):
        arrows = sorted({pair for _, pairs in copies for pair in pairs})
        groups[signature(word)].append({
            "word": word, "runs": [run for run, _ in copies], "arrows": arrows,
        })
    return groups


def inverse(perm):
    result = [0] * len(perm)
    for src, dst in enumerate(perm):
        result[dst] = src
    return tuple(result)


def compose(left, right):
    return tuple(left[p] for p in right)


def cycle_type(perm):
    return tuple(sorted(len(cycle) for cycle in split_chart(len(perm), enumerate(perm)).closed))


@dataclass(frozen=True)
class Chart:
    n: int
    closed: tuple
    paths: tuple
    unused: tuple

    @property
    def fixed_lengths(self):
        return tuple(sorted(map(len, self.closed)))

    @property
    def individual_min(self):
        return len(self.closed) + int(bool(self.paths or self.unused))

    @property
    def individual_max(self):
        return len(self.closed) + len(self.paths) + len(self.unused)

    @property
    def loose_type(self):
        return tuple(sorted(self.fixed_lengths + tuple(map(len, self.paths)) +
                            (1,) * len(self.unused)))


def split_chart(n, arrows):
    arrows = tuple(map(tuple, arrows))
    successor = dict(arrows)
    images = set(successor.values())
    if (len(successor) != len(arrows) or len(images) != len(arrows)
            or any(not (0 <= x < n and 0 <= y < n) for x, y in arrows)):
        raise ValueError("chart is not a partial bijection")
    paths, closed, seen = [], [], set()
    for first in sorted(successor.keys() - images):
        path = [first]
        while path[-1] in successor:
            path.append(successor[path[-1]])
        paths.append(tuple(path))
        seen.update(path)
    for first in sorted(successor):
        if first in seen:
            continue
        cycle = []
        here = first
        while here not in seen:
            cycle.append(here)
            seen.add(here)
            here = successor[here]
        assert here == first
        closed.append(tuple(cycle))
    paths.sort(key=lambda p: (-len(p), p))
    return Chart(n, tuple(closed), tuple(paths), tuple(sorted(set(range(n)) - seen)))


# The task has a 3 GiB envelope. Leave 2.5 GiB of headroom between RSS
# samples. Search can add at most 256 bounded 83-card states in that interval.
RSS_GUARD = 512 * 2**20


def peak_rss():
    amount = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return amount if sys.platform == "darwin" else amount * 1024


def check_memory():
    if peak_rss() >= RSS_GUARD:
        raise MemoryError("COPYCYCLES83 resident-memory guard")


class Capped(Exception):
    pass


@dataclass
class Budget:
    max_nodes: int
    seconds: float
    nodes: int = 0
    start: float = field(default_factory=monotonic)

    def take(self):
        self.nodes += 1
        if self.nodes % 256 == 1:
            check_memory()
        if self.nodes > self.max_nodes or monotonic() - self.start > self.seconds:
            raise Capped


def residual_bins(chart, lengths):
    counts = Counter(lengths)
    counts.subtract(chart.fixed_lengths)
    if sum(lengths) != chart.n or any(count < 0 for count in counts.values()):
        return None
    return tuple(sorted(counts.elements(), reverse=True))


def complete(chart, lengths, budget):
    """Return a completion or None. Raise Capped before asserting a negative."""
    capacities = residual_bins(chart, lengths)
    if capacities is None:
        return None
    loads = [list() for _ in capacities]
    capacities = list(capacities)
    dead = set()

    def place(index):
        budget.take()
        if index == len(chart.paths):
            return True
        key = (index, tuple(sorted(c for c in capacities if c > 1)))
        if key in dead:
            return False
        path = chart.paths[index]
        tried = set()
        for slot, capacity in enumerate(capacities):
            if capacity < len(path) or capacity in tried:
                continue
            tried.add(capacity)
            loads[slot].extend(path)
            capacities[slot] -= len(path)
            if place(index + 1):
                return True
            capacities[slot] = capacity
            del loads[slot][-len(path):]
        dead.add(key)
        return False

    if not place(0):
        return None
    perm = list(range(chart.n))
    unused = iter(chart.unused)
    for vertices, free in zip(loads, capacities):
        vertices.extend(next(unused) for _ in range(free))
    assert next(unused, None) is None
    for cycle in (*chart.closed, *loads):
        for src, dst in zip(cycle, cycle[1:] + cycle[:1]):
            perm[src] = dst
    return tuple(perm)


def mandatory_cycles(charts):
    mandatory = Counter()
    for chart in charts:
        mandatory |= Counter(chart.fixed_lengths)
    return tuple(sorted(mandatory.elements()))


def excess_partitions(total, ceiling, max_parts, budget):
    budget.take()
    if total == 0:
        yield ()
    elif max_parts:
        for first in range(min(total, ceiling), 0, -1):
            for tail in excess_partitions(total - first, first, max_parts - 1, budget):
                yield (first,) + tail


def shared_cycles(charts, budget):
    mandatory = mandatory_cycles(charts)
    n = charts[0].n
    assert all(chart.n == n for chart in charts)
    free = n - sum(mandatory)
    baseline = (max(chart.individual_min for chart in charts),
                min(chart.individual_max for chart in charts))
    out = {"mandatory": mandatory, "individual_ranges": [
        (chart.individual_min, chart.individual_max) for chart in charts],
        "baseline_intersection": baseline, "checked_max_candidates": 0}

    def admit(lengths):
        witnesses = []
        for chart in charts:
            witness = complete(chart, lengths, budget)
            if witness is None:
                return None
            witnesses.append(witness)
        return witnesses

    try:
        if free < 0:
            return dict(out, status="IMPOSSIBLE", proof="mandatory cycles exceed n")
        low_type = tuple(sorted(mandatory + ((free,) if free else ())))
        low = admit(low_type)
        if low is None:
            return dict(out, status="IMPOSSIBLE", proof="coalesced residual type fails",
                        coalesced_type=low_type)
        out.update(min_type=low_type, min_witnesses=low)
        max_optional = min(free, baseline[1] - len(mandatory))
        for count in range(max_optional, int(bool(free)) - 1, -1):
            for excess in excess_partitions(free - count, free - count, count, budget):
                lengths = tuple(sorted(mandatory + tuple(d + 1 for d in excess) +
                                       (1,) * (count - len(excess))))
                out["checked_max_candidates"] += 1
                high = admit(lengths)
                if high is not None:
                    return dict(out, status="FEASIBLE", count_range=(len(low_type), len(lengths)),
                                max_type=lengths, max_witnesses=high)
        raise AssertionError("minimum witness absent in maximum search")
    except Capped:
        return dict(out, status="UNKNOWN")


def oracle_possible(chart, lengths, budget):
    """Independent bin-first decision on counts of equal path weights."""
    capacities = residual_bins(chart, lengths)
    if capacities is None:
        return False
    capacities = tuple(c for c in capacities if c > 1)
    counts = Counter(map(len, chart.paths))
    weights = tuple(sorted(counts, reverse=True))

    @lru_cache(None)
    def fill(slot, left):
        budget.take()
        if not any(left):
            return True
        if slot == len(capacities):
            return False
        if sum(c * w for c, w in zip(left, weights)) > sum(capacities[slot:]):
            return False

        def allocate(weight_index, free, remaining):
            budget.take()
            if weight_index == len(left):
                return fill(slot + 1, tuple(remaining))
            weight = weights[weight_index]
            count = left[weight_index]
            for take in range(min(count, free // weight), -1, -1):
                if allocate(weight_index + 1, free - take * weight,
                            remaining + [count - take]):
                    return True
            return False

        return allocate(0, capacities[slot], [])

    return fill(0, tuple(counts[w] for w in weights))


def verify_witness(n, arrows, lengths, witness):
    assert sorted(witness) == list(range(n))
    assert all(witness[src] == dst for src, dst in arrows)
    unseen = set(range(n))
    found = []
    while unseen:
        first = min(unseen)
        here = first
        count = 0
        while here in unseen:
            unseen.remove(here)
            here = witness[here]
            count += 1
        assert here == first
        found.append(count)
    assert sorted(found) == sorted(lengths)


def capacity_partitions(total, count, least, budget):
    """Verifier enumerates actual bin lengths instead of excess partitions."""
    budget.take()
    if count == 0:
        if total == 0:
            yield ()
        return
    if count == 1:
        if total >= least:
            yield (total,)
        return
    for first in range(least, total // count + 1):
        for tail in capacity_partitions(total - first, count - 1, first, budget):
            yield (first,) + tail


def verify_result(charts, arrows, result, budget):
    if result["status"] == "UNKNOWN":
        return "UNKNOWN"
    n = charts[0].n
    # Compute the forced multiplicities without the primary union routine.
    mandatory = tuple(length for length in range(1, n + 1)
                      for _ in range(max(c.fixed_lengths.count(length) for c in charts)))
    assert tuple(result["mandatory"]) == mandatory
    free = n - sum(mandatory)
    decision = result["status"]
    try:
        if decision == "IMPOSSIBLE":
            if free >= 0:
                pooled = tuple(sorted(mandatory + ((free,) if free else ())))
                assert list(pooled) == list(result["coalesced_type"])
                assert any(not oracle_possible(chart, pooled, budget) for chart in charts)
            return "VERIFIED"
        low, high = result["count_range"]
        assert free >= 0 and low == len(mandatory) + int(bool(free))
        for key, count in (("min", low), ("max", high)):
            lengths = result[f"{key}_type"]
            witnesses = result[f"{key}_witnesses"]
            assert len(lengths) == count and sum(lengths) == n
            assert len(witnesses) == len(charts)
            for pairs, witness in zip(arrows, witnesses):
                verify_witness(n, pairs, lengths, witness)
        baseline_hi = min(chart.individual_max for chart in charts)
        for count in range(high + 1, baseline_hi + 1):
            for rest in capacity_partitions(free, count - len(mandatory), 1, budget):
                candidate = tuple(sorted(mandatory + rest))
                assert any(not oracle_possible(chart, candidate, budget) for chart in charts)
        return "VERIFIED"
    except Capped:
        return "UNKNOWN"
