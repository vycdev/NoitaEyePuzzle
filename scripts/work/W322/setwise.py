"""Common setwise pools with complete, replayable forced component merges."""

import argparse
from collections import defaultdict, deque
from itertools import product
import json
import random
import resource
import time

from screen import (ANCHOR, ATLAS, RESULTS, SIZE, all_permutations, atlas_passages,
                    eyes, group, incidences, save, utc)
from stationary import labels, popcount

SEED = 2026120432204
CAP = 120
BLOCK_SIZES = ((27, 30, 26), (30, 29, 24), (27, 28, 28),
               (55, 28), (62, 21), (66, 17))


class Partition:
    def __init__(self, size):
        self.parents = list(range(size))

    def find(self, value):
        while self.parents[value] != value:
            value = self.parents[value]
        return value

    def join(self, x, y):
        a, b = sorted((self.find(x), self.find(y)))
        if a == b:
            return False
        self.parents[b] = a
        return True

    def components(self):
        members = defaultdict(list)
        for label in range(len(self.parents)):
            members[self.find(label)].append(label)
        return tuple(tuple(xs) for xs in members.values())


def quotient_adjacency(row, partition):
    adj = defaultdict(list)
    for offset, x, y in row:
        a, b = partition.find(x), partition.find(y)
        if a != b:
            adj[a].append((b, offset))
            adj[b].append((a, offset))
    return adj


def bridges(adj):
    """Tarjan bridge audit by incidence ID, including multigraph parallels."""
    index, low = {}, {}
    cut = set()

    def visit(vertex, parent):
        index[vertex] = low[vertex] = len(index)
        for neighbor, edge in adj[vertex]:
            if edge == parent:
                continue
            if neighbor in index:
                low[vertex] = min(low[vertex], index[neighbor])
                continue
            visit(neighbor, edge)
            low[vertex] = min(low[vertex], low[neighbor])
            if low[neighbor] > index[vertex]:
                cut.add(edge)

    for vertex in adj:
        if vertex not in index:
            visit(vertex, None)
    return cut


def collapse(rows, size, budget):
    union = Partition(size)
    proof = []
    while True:
        previous = len(proof)
        for r, row in enumerate(rows):
            adj = quotient_adjacency(row, union)
            cut = bridges(adj) if budget else set()
            for offset, x, y in row:
                if offset not in cut and union.join(x, y):
                    proof.append((r, offset))
        if len(proof) == previous:
            return union.components(), proof


def alternate_path(row, union, edge):
    offset, x, y = edge
    start, end = union.find(x), union.find(y)
    assert start != end
    # Deliberately reconstruct the incidence neighbors directly with a scan.
    reached = {start: ()}
    queue = deque([start])
    while queue:
        vertex = queue.popleft()
        for other_offset, a, b in row:
            if other_offset == offset:
                continue
            a, b = union.find(a), union.find(b)
            if b == vertex:
                a, b = b, a
            if a != vertex or b in reached:
                continue
            reached[b] = reached[a] + (other_offset,)
            if b == end:
                return reached[b]
            queue.append(b)
    return None


def replay_collapse(rows, size, budget, proof):
    union = Partition(size)
    replayed = []
    by_offset = [{offset: (offset, x, y) for offset, x, y in row} for row in rows]
    for r, offset in proof:
        edge = by_offset[r][offset]
        path = alternate_path(rows[r], union, edge) if budget else ()
        assert path is not None
        assert union.join(edge[1], edge[2])
        replayed.append([r, offset, path])
    for row in rows:
        for edge in row:
            _, x, y = edge
            if union.find(x) != union.find(y):
                assert budget and alternate_path(row, union, edge) is None
    return union.components(), replayed


def subset_sums(weights):
    suffix = [1] * (len(weights) + 1)
    for i in range(len(weights) - 1, -1, -1):
        suffix[i] = suffix[i + 1] | (suffix[i + 1] << weights[i])
    return suffix


def primary_witness(rows, components, need, anchor, budget, tick):
    rank = {label: i for i, component in enumerate(components) for label in component}
    since = [[] for _ in components]
    for r, row in enumerate(rows):
        for _, x, y in row:
            a, b = sorted((rank[x], rank[y]))
            if a != b:
                since[b].append((a, r))
    weights = [len(c) for c in components]
    suffix = subset_sums(weights)
    crossing = [0] * len(rows)
    must = None if anchor is None else rank[anchor]

    def visit(i, remaining, chosen):
        tick()
        if remaining < 0 or not suffix[i] & (1 << remaining):
            return None
        if i == len(components):
            return chosen
        choices = (1,) if i == must else (0, 1)
        for value in choices:
            changed = [r for lower, r in since[i] if ((chosen >> lower) & 1) != value]
            for r in changed:
                crossing[r] += 1
            if all(crossing[r] <= budget for r in changed):
                answer = visit(i + 1, remaining - value * weights[i], chosen | (value << i))
                if answer is not None:
                    return answer
            for r in changed:
                crossing[r] -= 1
        return None

    outcome = visit(0, need, 0)
    if outcome is None:
        return None
    return {x for i in labels(outcome) for x in components[i]}


def independent_witness(rows, components, need, anchor, budget, tick):
    required = set()
    blocks = []
    for c in reversed(components):
        if anchor in c:
            required.update(c)
        else:
            blocks.append(c)
    weights = [len(c) for c in blocks]
    suffix = subset_sums(weights)
    checked = 0

    def unions(i, remaining, pool):
        tick()
        if remaining < 0 or not suffix[i] & (1 << remaining):
            return
        if remaining == 0:
            yield pool
            return
        if i < len(blocks):
            yield from unions(i + 1, remaining - weights[i], pool | set(blocks[i]))
            yield from unions(i + 1, remaining, pool)

    for pool in unions(0, need - len(required), required):
        checked += 1
        if all(sum((x in pool) != (y in pool) for _, x, y in row) <= budget for row in rows):
            return pool, checked
    return None, checked


def completion(rows, physical_rows, size, pool, budget):
    permutations, deleted = [], []
    for row, replay in zip(rows, physical_rows):
        partial = {}
        removed = []
        for offset, x, y in row:
            if (x in pool) != (y in pool):
                removed.append(offset)
            else:
                assert partial.setdefault(x, y) == y
        assert len(set(partial.values())) == len(partial)
        for bank in (pool, set(range(size)) - pool):
            missing_inputs = sorted(bank - partial.keys())
            missing_outputs = sorted(bank - set(partial.values()))
            assert len(missing_inputs) == len(missing_outputs)
            partial.update(zip(missing_inputs, missing_outputs))
        perm = [partial[x] for x in range(size)]
        assert sorted(perm) == list(range(size))
        assert {perm[x] for x in pool} == pool
        assert [offset for offset, x, y in replay if perm[x] != y] == removed
        assert len(removed) <= budget
        permutations.append(perm)
        deleted.append(removed)
    return {"pool": sorted(pool), "permutations": permutations, "removed_offsets": deleted}


def literal_setwise(rows, perms, size, budget, candidates):
    solutions = set(candidates)
    for row in rows:
        legal = [perm for perm, _ in perms if sum(perm[x] != y for _, x, y in row) <= budget]
        solutions = {mask for mask in solutions if any(
            all(mask & (1 << perm[x]) for x in labels(mask)) for perm in legal)}
    return solutions


def tiny_checks(rng):
    cache = {size: all_permutations(size) for size in range(2, 8)}
    cases = 0
    for j in range(96):
        size = 2 + j % 6
        rows = []
        for _ in range(1 + j % 5):
            n = rng.randrange(size + 1)
            cells = list(zip(rng.sample(range(size), n), rng.sample(range(size), n)))
            rows.append(incidences(arrow for arrow in cells for _ in range(rng.randint(1, 3))))
        for budget in (0, 1):
            components, proof = collapse(rows, size, budget)
            check, _ = replay_collapse(rows, size, budget, proof)
            assert components == check
            feasible = literal_setwise(rows, cache[size], size, budget, range(1, (1 << size) - 1))
            for anchor, need in product((None, 0), range(1, size)):
                expected = any(popcount(m) == need and (anchor is None or m & 1) for m in feasible)
                a = primary_witness(rows, components, need, anchor, budget, lambda: None)
                b, _ = independent_witness(rows, components, need, anchor, budget, lambda: None)
                assert (a is not None) == (b is not None) == expected
                if expected:
                    assert sum(1 << x for x in a) in feasible
                    assert sum(1 << x for x in b) in feasible
                    completion(rows, rows, size, a, budget)
                cases += 1
    return cases


def planted_rows(rng, passages, sizes):
    shuffled = list(range(SIZE))
    rng.shuffle(shuffled)
    blocks = []
    cycles = []
    pos = 0
    for count in sizes:
        block = shuffled[pos:pos + count]
        pos += count
        blocks.append(set(block))
        for i in range(1, count, 10):
            loop = [block[0]] + block[i:i + 10]
            cycles.append(dict(zip(loop, loop[1:] + loop[:1])))
    assert pos == SIZE
    x = shifted = shuffled[1]
    y = shuffled[sizes[0] + 1]
    rows = []
    for i, p in enumerate(passages):
        special = shifted if i < 2 else None
        exclude = {x, y} if i < 2 else set()
        cycle = cycles.pop(0) if i >= 2 and cycles else {}
        fillers = rng.sample(sorted(set(range(SIZE)) - cycle.keys() - exclude),
                             p.distinct - len(cycle) - (special is not None))
        left, right = fillers[:4], fillers[4:8]
        core = list(cycle) + fillers[8:]
        if special is not None:
            core.append(special)
        repeats = p.length - p.distinct
        if i == 1:
            core.append(special)
            repeats -= 1
        core.extend(rng.choices(fillers[8:], k=repeats))
        rng.shuffle(core)
        tape = left + core + right
        assert len(tape) == p.length and len(set(tape)) == p.distinct
        rows.append(incidences((label, cycle.get(label, label)) for label in tape))
    assert not cycles
    return rows, blocks, x, y


def planted_checks(rng):
    passages = atlas_passages(ATLAS.read_text())
    cases = 0
    for trial in range(24):
        sizes = BLOCK_SIZES[trial % len(BLOCK_SIZES)]
        rows, plants, x, y = planted_rows(rng, passages, sizes)
        for trim, fault in product((0, 4), (None, 0, 1)):
            data = [[(i, a, b if r != fault or a != x else y)
                     for i, a, b in row if trim <= i < p.length - trim]
                    for r, p, row in zip(range(18), passages, rows)]
            for budget in (0, 1):
                expected = plants
                if fault == 1 or (fault == 0 and not budget):
                    expected = [plants[0] | plants[1], *plants[2:]]
                partition, proof = collapse(data, SIZE, budget)
                replayed, _ = replay_collapse(data, SIZE, budget, proof)
                assert partition == replayed
                assert {frozenset(c) for c in partition} == {frozenset(c) for c in expected}
                legal = [set().union(*(expected[i] for i in labels(m)))
                         for m in range(1, (1 << len(expected)) - 1)]
                for anchor, need in product((None, ANCHOR), range(1, SIZE)):
                    anticipated = any(len(s) == need and (anchor is None or anchor in s) for s in legal)
                    a = primary_witness(data, partition, need, anchor, budget, lambda: None)
                    b, _ = independent_witness(data, partition, need, anchor, budget, lambda: None)
                    assert (a is not None) == (b is not None) == anticipated
                    if anticipated:
                        assert a in legal and b in legal
                        completion(data, data, SIZE, a, budget)
                    cases += 1
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    parser.add_argument("--trim", type=int, choices=(0, 4))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP + 1))
    start, started = time.process_time(), utc()
    if args.phase == "qualify":
        rng = random.Random(SEED)
        out = {"start_utc": started, "seed": SEED, "tiny_grades": tiny_checks(rng),
               "plant_grades": planted_checks(rng), "end_utc": utc(),
               "cpu_s": time.process_time() - start}
        save("setwise_qualification.json", out)
        print(out, flush=True)
        return
    assert args.trim is not None
    assert json.loads((RESULTS / "setwise_qualification.json").read_text())["plant_grades"] > 0
    passages, arrows, physical, _ = eyes()
    rows = group(passages, arrows, args.trim)
    physical_rows = group(passages, physical, args.trim)
    receipt = {"start_utc": started, "cases": {}, "trim_per_end": args.trim, "status": "RUNNING"}

    def tick():
        if time.process_time() - start >= CAP - 1:
            raise TimeoutError("aggregate CPU cap")

    try:
        for budget in (0, 1):
            components, proof = collapse(rows, SIZE, budget)
            check, replayed = replay_collapse(physical_rows, SIZE, budget, proof)
            assert components == check
            out = {"components": components, "proof": replayed, "sizes": {}}
            receipt["cases"][budget] = out
            for anchor, need in product((None, ANCHOR), (27, 30)):
                a = primary_witness(rows, components, need, anchor, budget, tick)
                b, checked = independent_witness(physical_rows, check, need, anchor, budget, tick)
                assert (a is not None) == (b is not None)
                found = {"feasible": a is not None, "independent_candidates": checked}
                if a is not None:
                    found["completion"] = completion(rows, physical_rows, SIZE, a, budget)
                out["sizes"][f"{'anchor' if anchor is not None else 'free'}_{need}"] = found
        receipt["status"] = "COMPLETE"
    except TimeoutError:
        receipt["status"] = "UNKNOWN"
    receipt["end_utc"] = utc()
    receipt["cpu_s"] = time.process_time() - start
    save(f"setwise_trim{args.trim}.json", receipt)
    print(receipt["status"], {budget: sorted(map(len, case["components"]), reverse=True)
                              for budget, case in receipt["cases"].items()}, flush=True)


if __name__ == "__main__":
    main()
