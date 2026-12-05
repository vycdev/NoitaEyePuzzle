"""Resolve setwise size feasibility through two exact Boolean branch routes."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
import random
import resource
import time

from screen import (ANCHOR, RESULTS, SIZE, all_permutations, eyes, group,
                    incidences, save, utc)
from setwise import (Partition, collapse, completion, literal_setwise, replay_collapse,
                     subset_sums)
from stationary import labels, popcount

CAP = 55
SEED = 2026120432208


def forest_options(edges, count):
    options = set()
    for omitted in range(-1, len(edges)):
        graph = Partition(count)
        for i, (x, y) in enumerate(edges):
            if i != omitted:
                graph.join(x, y)
        grouped = tuple(sum(1 << x for x in c) for c in graph.components() if len(c) > 1)
        options.add(grouped)
    return tuple(sorted(options))


def clauses_for(edges):
    forbidden = set()
    for (a, b), (x, y) in combinations(edges, 2):
        for (u, v), (i, j) in product(((a, b), (b, a)), ((x, y), (y, x))):
            ones, zeroes = (1 << u) | (1 << i), (1 << v) | (1 << j)
            if not ones & zeroes:
                forbidden.add((ones, zeroes))
    return forbidden


class ConstraintSearch:
    def __init__(self, rows, components, need, anchor, tick, variant):
        self.components = components
        self.weights = list(map(len, components))
        self.need = need
        self.bits = (1 << len(components)) - 1
        self.link = {label: i for i, c in enumerate(components) for label in c}
        self.anchor = 0 if anchor is None else 1 << self.link[anchor]
        self.tick = tick
        self.variant = variant
        self.stats = Counter()
        edges = [[(self.link[x], self.link[y]) for _, x, y in r if self.link[x] != self.link[y]]
                 for r in rows]
        self.edges = edges
        self.degree = Counter(v for row in edges for edge in row for v in edge)
        if variant == "forest":
            self.constraints = [forest_options(e, len(components)) for e in edges]
        else:
            self.constraints = tuple(sorted(set().union(*(clauses_for(e) for e in edges))))

    def weight(self, mask):
        return sum(self.weights[v] for v in labels(mask))

    def search(self):
        too_large = sum(1 << v for v, w in enumerate(self.weights) if w > self.need)
        if too_large & self.anchor:
            self.stats["component_size"] += 1
            return None
        found = self.branch(self.anchor, too_large)
        if found is None:
            return None
        return {x for i in labels(found) for x in self.components[i]}

    def forest_step(self, one, zero):
        plus, minus = 0, 0
        for options in self.constraints:
            pos, neg = self.bits, self.bits
            feasible = False
            for blocks in options:
                a, b = 0, 0
                for block in blocks:
                    if block & one:
                        if block & zero:
                            break
                        a |= block
                    elif block & zero:
                        b |= block
                else:
                    feasible = True
                    pos &= a
                    neg &= b
                    if not pos and not neg:
                        break
            if not feasible:
                return None
            plus |= pos
            minus |= neg
        return one | plus, zero | minus

    def clause_step(self, one, zero):
        plus, minus = 0, 0
        known = one | zero
        for yes, no in self.constraints:
            if yes & zero or no & one:
                continue
            unknown = (yes | no) & ~known
            if not unknown:
                return None
            if not unknown & (unknown - 1):
                if unknown & yes:
                    minus |= unknown
                else:
                    plus |= unknown
        return one | plus, zero | minus

    def conflicting_pairs(self, one, zero, free):
        pairs = set()
        if self.variant == "forest":
            for row in self.edges:
                # Any two distinct incidences from eligible components to
                # forced-out labels would both cross if those components enter.
                opposing = {a for x, y in row for a, b in ((x, y), (y, x))
                            if (1 << a) & free and (1 << b) & zero}
                pairs.update(combinations(sorted(opposing), 2))
            # Independently inspect the literal two physical incidences for
            # every candidate pair admitted to this bound.
            for a, b in pairs:
                assert any(
                    any(x == a and (1 << y) & zero or y == a and (1 << x) & zero for x, y in row)
                    and any(x == b and (1 << y) & zero or y == b and (1 << x) & zero for x, y in row)
                    for row in self.edges
                )
        else:
            for yes, no in self.constraints:
                if yes & zero or no & ~zero:
                    continue
                unknown_ones = yes & ~one
                if popcount(unknown_ones) == 2:
                    pairs.add(tuple(labels(unknown_ones)))
            for a, b in pairs:
                chosen = one | (1 << a) | (1 << b)
                assert any(not (yes & ~chosen or no & ~zero) for yes, no in self.constraints)
        return pairs

    def clique_bound(self, one, zero, free):
        packed = []
        incompatible = [0] * len(self.components)
        pairs = self.conflicting_pairs(one, zero, free)
        for a, b in pairs:
            incompatible[a] |= 1 << b
            incompatible[b] |= 1 << a
        order = sorted(labels(free), key=lambda x: (-popcount(incompatible[x]), -self.weights[x], x))
        for v in order:
            m = 1 << v
            for i, bucket in enumerate(packed):
                if not bucket & ~incompatible[v]:
                    packed[i] |= m
                    break
            else:
                packed.append(m)
        for bucket in packed:
            assert all((a, b) in pairs for a, b in combinations(labels(bucket), 2))
        return self.weight(one) + sum(max(self.weights[v] for v in labels(bucket))
                                      for bucket in packed)

    def branch(self, one, zero):
        self.tick()
        self.stats["nodes"] += 1
        prop = self.forest_step if self.variant == "forest" else self.clause_step
        while not one & zero:
            remaining = self.need - self.weight(one)
            free = self.bits & ~(one | zero)
            if remaining < 0:
                break
            reachable = subset_sums([self.weights[v] for v in labels(free)])[0]
            if not reachable & (1 << remaining):
                break
            if remaining == 0:
                zero |= free
            elif self.weight(free) == remaining:
                one |= free
            result = prop(one, zero)
            if result is None:
                self.stats["constraint_prunes"] += 1
                return None
            if result == (one, zero):
                free = self.bits & ~(one | zero)
                if not free:
                    return one
                if self.clique_bound(one, zero, free) < self.need:
                    self.stats["clique_prunes"] += 1
                    return None
                if self.variant == "forest":
                    pivot = max(labels(free), key=lambda x: (self.degree[x], self.weights[x], -x))
                else:
                    pivot = max(labels(free), key=lambda x: (self.degree[x], self.weights[x], x))
                bit = 1 << pivot
                if self.variant == "forest":
                    yes = self.branch(one | bit, zero)
                    return self.branch(one, zero | bit) if yes is None else yes
                no = self.branch(one, zero | bit)
                return self.branch(one | bit, zero) if no is None else no
            one, zero = result
        self.stats["cardinality_prunes"] += 1
        return None


def verify_disposition(rows, pool, need, anchor):
    if pool is not None:
        assert len(pool) == need and (anchor is None or anchor in pool)
        assert all(sum((x in pool) != (y in pool) for _, x, y in r) <= 1 for r in rows)


def test_tiny():
    rng = random.Random(SEED)
    by_size = {n: all_permutations(n) for n in range(2, 8)}
    cases = 0
    for i in range(96):
        size = 2 + i % 6
        rows = []
        for _ in range(1 + i % 5):
            n = rng.randrange(size + 1)
            pairs = zip(rng.sample(range(size), n), rng.sample(range(size), n))
            rows.append(incidences(arrow for arrow in pairs for _ in range(rng.randint(1, 3))))
        all_sets = literal_setwise(rows, by_size[size], size, 1, range(1, (1 << size) - 1))
        partition, proof = collapse(rows, size, 1)
        replayed, _ = replay_collapse(rows, size, 1, proof)
        assert replayed == partition
        for need, anchor in product(range(1, size), (None, 0)):
            expected = any(popcount(m) == need and (anchor is None or m & 1) for m in all_sets)
            for variant in ("forest", "clause"):
                attempt = ConstraintSearch(rows, partition, need, anchor, lambda: None, variant)
                pool = attempt.search()
                assert (pool is not None) == expected
                verify_disposition(rows, pool, need, anchor)
            cases += 1
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP + 1))
    start, started = time.process_time(), utc()
    out = {"start_utc": started, "status": "RUNNING"}

    def tick():
        if time.process_time() - start >= CAP - 1:
            raise TimeoutError("aggregate CPU cap")

    if args.phase == "qualify":
        out.update(seed=SEED, qualification=test_tiny(), status="COMPLETE")
        name = "setwise_retry_qualification.json"
    else:
        qualification = json.loads((RESULTS / "setwise_retry_qualification.json").read_text())
        assert qualification["status"] == "COMPLETE"
        previous = json.loads((RESULTS / "setwise_trim4.json").read_text())["cases"]["1"]
        recorded = [(r, offset) for r, offset, _ in previous["proof"]]
        passages, arrows, physical, _ = eyes()
        rows = group(passages, arrows, 4)
        physical_rows = group(passages, physical, 4)
        replayed, proof = replay_collapse(physical_rows, SIZE, 1, recorded)
        assert [list(c) for c in replayed] == previous["components"]
        assert [[r, o, list(path)] for r, o, path in proof] == previous["proof"]
        cases = {}
        out.update(cases=cases, component_sizes=list(map(len, replayed)))
        try:
            for anchor, need in product((ANCHOR, None), (27, 30)):
                a = ConstraintSearch(rows, replayed, need, anchor, tick, "forest")
                b = ConstraintSearch(physical_rows, replayed, need, anchor, tick, "clause")
                aa, bb = a.search(), b.search()
                assert (aa is not None) == (bb is not None)
                verify_disposition(physical_rows, aa, need, anchor)
                verify_disposition(physical_rows, bb, need, anchor)
                case = {"feasible": aa is not None, "forest": a.stats, "clause": b.stats}
                if aa is not None:
                    case["completion"] = completion(rows, physical_rows, SIZE, aa, 1)
                cases[f"{'anchor' if anchor is not None else 'free'}_{need}"] = case
            out["status"] = "COMPLETE"
        except TimeoutError:
            out["status"] = "UNKNOWN"
        name = "setwise_retry_trim4.json"
    out["end_utc"] = utc()
    out["cpu_s"] = time.process_time() - start
    save(name, out)
    print(out["status"], out.get("qualification", out.get("cases")), flush=True)


if __name__ == "__main__":
    main()
