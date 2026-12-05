"""Measure whether synthetic W341 matches can preserve the registered atlas structure."""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from itertools import combinations, product
from random import Random
from time import perf_counter

import replay
import screen

SEED = 20261203344
MOD = 83
TRIES = 128


@dataclass(frozen=True)
class Constraints:
    size: int
    equals: tuple
    unequal: tuple

    def add(self, equals=(), unequal=()):
        return Constraints(self.size, self.equals + tuple(equals), self.unequal + tuple(unequal))


class Differences:
    """Track x[cell] minus x[parent] modulo 83."""

    def __init__(self, size):
        self.parents = list(range(size))
        self.legs = [0] * size
        self.sizes = [1] * size

    def root(self, cell):
        parent = self.parents[cell]
        if parent != cell:
            ancestor, leg = self.root(parent)
            self.parents[cell] = ancestor
            self.legs[cell] = (self.legs[cell] + leg) % MOD
        return self.parents[cell], self.legs[cell]

    def impose(self, relation):
        left, right, delta = relation
        a, pa = self.root(left)
        b, pb = self.root(right)
        gap = (delta + pa - pb) % MOD
        if a == b:
            return gap == 0
        if self.sizes[a] < self.sizes[b]:
            a, b = b, a
            gap = -gap % MOD
        self.parents[b] = a
        self.legs[b] = gap
        self.sizes[a] += self.sizes[b]
        return True


def graph_algebra(constraints):
    """Independent signed-potential traversal, with no union or compression."""
    graph = [[] for _ in range(constraints.size)]
    for left, right, delta in constraints.equals:
        graph[left].append((right, delta))
        graph[right].append((left, -delta))
    marks = {}
    for root in range(constraints.size):
        if root in marks:
            continue
        marks[root] = root, 0
        queue = deque([root])
        while queue:
            node = queue.popleft()
            component, value = marks[node]
            for other, delta in graph[node]:
                implied = component, (value + delta) % MOD
                if other in marks:
                    if marks[other] != implied:
                        return "cycle"
                else:
                    marks[other] = implied
                    queue.append(other)
    for left, right, delta in constraints.unequal:
        a, x = marks[left]
        b, y = marks[right]
        if a == b and (y - x) % MOD == delta:
            return "forced_equality"
    return "consistent"


def construct(components, banned, rng):
    graph = defaultdict(lambda: defaultdict(set))
    for a, b, delta in banned:
        graph[a][b].add(delta)
        graph[b][a].add(-delta % MOD)
    pressure = {root: sum(map(len, graph[root].values())) for root in components}
    for attempt in range(1, TRIES + 1):
        wanted = sorted(components, key=lambda root: (-pressure[root], rng.random()))
        base = {}
        for root in wanted:
            forbidden = {
                (base[other] - offset) % MOD for other, offsets in graph[root].items()
                if other in base for offset in offsets
            }
            if len(forbidden) == MOD:
                break
            base[root] = rng.choice([rank for rank in range(MOD) if rank not in forbidden])
        if len(base) == len(components):
            return base, attempt
    return None, TRIES


def solve(constraints, rng):
    sets = Differences(constraints.size)
    independent = graph_algebra(constraints)
    for relation in constraints.equals:
        if not sets.impose(relation):
            assert independent == "cycle"
            return dict(state="infeasible", reason="cycle", relation=relation)
    assert independent != "cycle"
    potentials = [sets.root(i) for i in range(constraints.size)]
    banned = set()
    for relation in constraints.unequal:
        left, right, raw = relation
        a, pa = potentials[left]
        b, pb = potentials[right]
        delta = (raw + pa - pb) % MOD
        if a == b:
            if delta == 0:
                assert independent == "forced_equality"
                return dict(state="infeasible", reason="forced_equality", relation=relation)
        else:
            banned.add((a, b, delta))
    assert independent == "consistent"
    base, attempt = construct(sorted({root for root, _ in potentials}), sorted(banned), rng)
    if base is None:
        return dict(state="unknown", attempts=attempt)
    witness = [(base[root] + offset) % MOD for root, offset in potentials]
    assert check(witness, constraints)
    return dict(state="feasible", attempts=attempt, ranks=witness)


def check(values, system):
    return all((values[j] - values[i]) % MOD == shift for i, j, shift in system.equals) and all(
        (values[j] - values[i]) % MOD != shift for i, j, shift in system.unequal
    )


def split_by_names(named_cells):
    representative = {}
    same = []
    for token, (cell, clock) in named_cells:
        if token in representative:
            lead, previous = representative[token]
            same.append((lead, cell, (clock - previous) % MOD))
        else:
            representative[token] = cell, clock
    different = [(i, j, (b - a) % MOD)
                 for (i, a), (j, b) in combinations(representative.values(), 2)]
    return same, different


def equations(patterns, texts, starts, offsets, clock):
    """Atlas and cipher constraints share variables, never named Eye ranks."""
    width = len(patterns[0])
    equals, unequal = [], []
    for leg, pattern in enumerate(patterns):
        rels = ((label, (leg * width + i, 0)) for i, label in enumerate(pattern))
        same, different = split_by_names(rels)
        equals.extend(same)
        unequal.extend(different)
    justified = []
    for leg, (tokens, start, offset) in enumerate(zip(texts, starts, offsets)):
        justified.extend(
            (symbol, (leg * width + rel, clock * (start + rel)))
            for rel, symbol in enumerate(tokens, offset)
        )
    same, different = split_by_names(justified)
    return Constraints(2 * width, tuple(equals + same), tuple(unequal + different))


def literal_relations(width, one_position):
    equals, unequal = [], []
    for relative in range(width):
        target = equals if relative == one_position else unequal
        target.append((relative, relative + width, 0))
    return equals, unequal


def semantic_witness(witness, patterns, sources, starts, offsets, clock, aligned):
    """Check all atlas relations and re-emit the source after independent naming."""
    width = len(patterns[0])
    legs = witness[:width], witness[width:]
    assert all(replay.has_no_double(ranks) for ranks in legs)
    for raw, pattern in zip(legs, patterns):
        assert replay.kernel(raw) == replay.kernel(pattern)
    if aligned is not None:
        assert sum(a == b for a, b in zip(*legs)) == aligned
    source_sequence = tuple(sources[0]) + tuple(sources[1])
    found, sites = [], []
    for tokens, rank, start, offset in zip(sources, legs, starts, offsets):
        found.extend(rank[offset:offset + len(tokens)])
        sites.extend(range(start + offset, start + offset + len(tokens)))
    corrected = [(raw - clock * time) % MOD for raw, time in zip(found, sites)]
    assert replay.kernel(source_sequence) == replay.kernel(corrected)
    # First occurrence gives each synthetic token's value without a key search.
    least = {token: corrected[source_sequence.index(token)] for token in set(source_sequence)}
    assert [(least[token] + clock * time) % MOD
            for token, time in zip(source_sequence, sites)] == found


def bundled(pattern, texts, starts, offsets, step, literals, rng):
    system = equations(pattern, texts, starts, offsets, step)
    results = {"without_count": solve(system, rng)}
    cases = []
    width = len(pattern[0])
    matches = range(width) if literals else (None,)
    for position in matches:
        same, different = literal_relations(width, position)
        result = solve(system.add(same, different), rng)
        cases.append(dict(aligned_position=position, result=result))
        assert not (results["without_count"]["state"] == "infeasible"
                    and result["state"] != "infeasible")
        if result["state"] == "feasible":
            break
    if results["without_count"]["state"] == "feasible":
        semantic_witness(results["without_count"]["ranks"], pattern, texts, starts, offsets, step, None)
    if cases[-1]["result"]["state"] == "feasible":
        semantic_witness(cases[-1]["result"]["ranks"], pattern, texts, starts, offsets, step, literals)
    outcomes = {case["result"]["state"] for case in cases}
    status = "feasible" if "feasible" in outcomes else ("unknown" if "unknown" in outcomes else "infeasible")
    return dict(**results, with_count=status, cases=cases)


def controls(rng):
    tallies = Counter()
    witnesses = []
    for index in range(24):
        width = 25 + index % 10
        pattern = [0, 1, *range(2, 12)]
        while len(pattern) < width:
            pattern.append(rng.choice([label for label in range(2, 12) if label != pattern[-1]]))
        first = rng.sample(range(MOD), 12)
        second = rng.sample([rank for rank in range(MOD) if rank not in first], 12)
        literals = (index // 2) % 2
        if literals:
            second[0] = first[0]
        expected = [first[label] for label in pattern] + [second[label] for label in pattern]
        starts = rng.randint(26, 109), rng.randint(26, 109)
        offsets = (0, 4) if (index // 4) % 2 else (4, 0)
        clock = index % 2
        widths = rng.randint(8, 20), rng.randint(8, 20)
        source = tuple(
            tuple(f"Q{(expected[leg * width + cell] - clock * (start + cell)) % MOD}"
                  for cell in range(offset, offset + size))
            for leg, (start, offset, size) in enumerate(zip(starts, offsets, widths))
        )
        system = equations((pattern, pattern), source, starts, offsets, clock)
        same, different = literal_relations(width, 0 if literals else None)
        system = system.add(same, different)
        assert check(expected, system)
        feasible = solve(system, rng)
        assert feasible["state"] == "feasible"
        semantic_witness(feasible["ranks"], (pattern, pattern), source, starts, offsets, clock, literals)
        tallies["positive"] += feasible["state"] == "feasible"
        i, j, shift = system.equals[0]
        if index % 2:
            adverse = system.add(equals=[(i, j, (shift + 1) % MOD)])
        else:
            adverse = system.add(unequal=[(i, j, shift)])
        blocked = solve(adverse, rng)
        assert blocked["state"] == "infeasible"
        tallies[blocked["reason"]] += 1
        witnesses.append(dict(index=index, clock=clock, literals=literals, start=starts,
                              offsets=offsets, expected=expected, feasible=feasible, blocked=blocked))
    return tallies, witnesses


def atlas_counts():
    path = screen.ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
    table = path.read_text(encoding="utf-8").split("## Passage table")[1].split("## Context")[0]
    return {fields[1]: int(fields[6]) for line in table.splitlines() if line.startswith("| P")
            for fields in [[field.strip() for field in line.split("|")]]}


def pattern_of(values):
    symbols = {}
    return tuple(symbols.setdefault(value, len(symbols)) for value in values)


def main():
    begin = perf_counter()
    rng = Random(SEED)
    control_counts, control_log = controls(rng)
    source = screen.original_texts()
    bodies, _ = replay.physical_bodies()
    atlas = replay.read_atlas()
    literal = atlas_counts()
    rows = []
    nested_count = defaultdict(Counter)
    variants = Counter()
    for identifier, regions in atlas.items():
        raw = [bodies[panel][start:stop] for panel, start, stop in regions]
        pattern = tuple(pattern_of(leg) for leg in raw)
        assert pattern[0] == pattern[1]
        assert sum(a == b for a, b in zip(*raw)) == literal[identifier] in (0, 1)
        for swap in (False, True):
            starts = tuple(region[1] for region in (regions[::-1] if swap else regions))
            for units, clock in screen.ARMS:
                texts = source[units].eagle, source[units].hawk
                name = screen.arm_name(units, clock)
                for offsets in product(screen.OFFSETS, repeat=2):
                    result = bundled(pattern, texts, starts, offsets, clock, literal[identifier], rng)
                    group = "aligned" if offsets[0] == offsets[1] else "crossed"
                    for control in ("without_count", "with_count"):
                        detail = result[control]
                        nested_count[group, name, control][detail["state"] if isinstance(detail, dict) else detail] += 1
                    for case in result["cases"]:
                        variants[case["result"]["state"]] += 1
                    rows.append(dict(row=identifier, swap=swap, arm=name, starts=starts,
                                     offsets=offsets, literals=literal[identifier], **result))
    assert len(rows) == 576
    counts = {"/".join(key): value for key, value in nested_count.items()}
    screen.dump("atlas_feasibility.json", dict(
        seed=SEED, trials=TRIES, settings=len(rows), tested_aligned_match_positions=variants,
        controls=control_counts, control_log=control_log, tally=counts,
        rows=rows, seconds=perf_counter() - begin,
    ))
    print(f"Atlas feasibility: {len(rows)} settings; {control_counts}")
    for key, count in counts.items():
        print(key, dict(count))


if __name__ == "__main__":
    main()
