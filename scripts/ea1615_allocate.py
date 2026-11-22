"""Optimize known contiguous starts using only synthetic glyph sequences."""

from collections import defaultdict
from itertools import combinations, product
from math import ceil, floor
from pathlib import Path
from random import Random
import sys

from ortools.sat.python import cp_model

from ca1613_allocate import allocate as greedy, export_crib, opening_lengths
from fm1577_common import awake, read, write
from fm1577_worker import limit_reads
from lg1603_runtime import configure_worker

RADIUS = 12
RELOCATION = 12


def bounds(glyphs, lengths, standard, radius):
    assert tuple(map(len, glyphs)) == tuple(lengths)
    openings = [0] * len(lengths)
    for i, j, length in opening_lengths(glyphs):
        openings[i] = max(openings[i], length)
        openings[j] = max(openings[j], length)
    assert all(lo <= cut <= n for lo, cut, n in zip(openings, standard, lengths, strict=True))
    return ([max(lo, cut - radius) for lo, cut in zip(openings, standard, strict=True)],
            [min(n, cut + radius) for n, cut in zip(lengths, standard, strict=True)])


def optimize(glyphs, lengths, standard, stop, radius=RADIUS, relocation=RELOCATION, save=None):
    lows, highs = bounds(glyphs, lengths, standard, radius)
    model = cp_model.CpModel()
    cuts = [model.new_int_var(lo, hi, f"cut_{i}")
            for i, (lo, hi) in enumerate(zip(lows, highs, strict=True))]
    model.add(sum(cuts) == sum(standard))
    additions = []
    for i, (cut, ref, hi) in enumerate(zip(cuts, standard, highs, strict=True)):
        extra = model.new_int_var(0, hi - ref, f"positive_{i}")
        model.add_max_equality(extra, [cut - ref, 0])
        additions.append(extra)
    model.add(sum(additions) >= relocation)

    guaranteed = set()
    options = defaultdict(list)
    for body, line in enumerate(glyphs):
        first = {}
        for position, pair in enumerate(zip(line, line[1:highs[body]]), start=2):
            first.setdefault(pair, position)
        for pair, threshold in first.items():
            if threshold <= lows[body]:
                guaranteed.add(pair)
            else:
                options[pair].append((body, threshold))
    thresholds = {}
    covered = []
    for pair in sorted(options.keys() - guaranteed):
        hits = []
        for body, threshold in options[pair]:
            index = (body, threshold)
            if index not in thresholds:
                active = model.new_bool_var(f"cut_{body}_reaches_{threshold}")
                model.add(cuts[body] >= threshold).only_enforce_if(active)
                model.add(cuts[body] < threshold).only_enforce_if(~active)
                thresholds[index] = active
            hits.append(thresholds[index])
        seen = model.new_bool_var(f"pair_{pair[0]}_{pair[1]}")
        model.add_max_equality(seen, hits)
        covered.append(seen)
    coverage = len(guaranteed) + sum(covered)

    # The score orders all vectors lexicographically in the actual body domains.
    weight = 1
    rank = 0
    for cut, lo, hi in reversed(list(zip(cuts, lows, highs, strict=True))):
        rank += (cut - lo) * weight
        weight *= hi - lo + 1

    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 1615
    solver.parameters.absolute_gap_limit = 0
    solver.parameters.relative_gap_limit = 0

    def solve():
        remaining = stop - awake() - .20
        if remaining <= 0:
            return cp_model.UNKNOWN
        solver.parameters.max_time_in_seconds = remaining
        return solver.solve(model)

    model.maximize(coverage)
    first = solve()
    assert first != cp_model.MODEL_INVALID
    record = dict(status="OPTIMIZATION_CAP", coverage_status=solver.status_name(first),
                  lower_cuts=lows, upper_cuts=highs, guaranteed_pairs=len(guaranteed),
                  variable_pairs=len(covered), coverage=None,
                  coverage_upper_bound=len(guaranteed) + len(covered), cuts=None,
                  lex_status="NOT_RUN")
    if first == cp_model.INFEASIBLE:
        return record | dict(status="INFEASIBLE", coverage_upper_bound=None)
    if first in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        record.update(coverage=round(solver.objective_value),
                      coverage_upper_bound=(round(solver.best_objective_bound)
                                            if first == cp_model.OPTIMAL
                                            else ceil(solver.best_objective_bound)),
                      cuts=[solver.value(cut) for cut in cuts])
    if first != cp_model.OPTIMAL:
        return record

    assert record["coverage"] == record["coverage_upper_bound"]
    record["status"] = "TIE_CAP"
    if save:
        save(record)
    model.add(coverage == record["coverage"])
    for cut, value in zip(cuts, record["cuts"], strict=True):
        model.add_hint(cut, value)
    model.minimize(rank)
    second = solve()
    assert second not in (cp_model.MODEL_INVALID, cp_model.INFEASIBLE)
    record["lex_status"] = solver.status_name(second)
    if second in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        vector = [solver.value(cut) for cut in cuts]
        integer_rank = 0
        for value, lo, hi in zip(vector, lows, highs, strict=True):
            integer_rank = integer_rank * (hi - lo + 1) + value - lo
        assert round(solver.objective_value) == integer_rank
        # An optimal integral objective can be reported just below its integer
        # after the solver unwinds its internal floating-point scaling.
        rank_bound = (round(solver.best_objective_bound) if second == cp_model.OPTIMAL
                      else floor(solver.best_objective_bound))
        record.update(cuts=vector, rank=integer_rank, rank_lower_bound=rank_bound)
    if second == cp_model.OPTIMAL:
        assert record["rank"] == record["rank_lower_bound"]
        record["status"] = "OPTIMAL"
    return record


def recount(glyphs, lengths, standard, cuts, radius=RADIUS):
    """Check a vector using sliced prefixes and an independent opening scan."""
    assert len(cuts) == len(standard) == len(lengths) == len(glyphs)
    assert all(type(cut) is int for cut in cuts)
    assert sum(cuts) == sum(standard)
    for i, (body, length, ref, cut) in enumerate(zip(glyphs, lengths, standard, cuts, strict=True)):
        assert len(body) == length and 0 <= cut <= length and abs(cut - ref) <= radius
        for j, other in enumerate(glyphs):
            if i != j and cut < min(length, len(other)):
                assert body[:cut + 1] != other[:cut + 1]
    pairs = set()
    for line, cut in zip(glyphs, cuts, strict=True):
        start = line[:cut]
        pairs.update(zip(start, start[1:]))
    return len(pairs), sum(new - old for new, old in zip(cuts, standard, strict=True) if new > old)


def toy(stop):
    coordinated = ((0, 1, 0, 1, 0), (2, 3, 2, 3, 4))
    shared = ((0, 1, 0, 1, 2), (0, 1, 3, 4, 0), (0, 1, 5, 3, 2))
    tied = ((0, 1, 0, 1, 0), (2, 3, 2, 3, 2), (4, 5, 4, 5, 4))
    fixtures = [
        ("coordinated", coordinated, (5, 3), 2, 2),
        ("over_relocation_bound", coordinated, (5, 3), 2, 3),
        ("lex_ties", tied, (3, 3, 3), 1, 1),
        ("shared_export", shared, (4, 3, 3), 2, 1),
    ]
    rng = Random(1615)
    for index in range(80):
        lines = tuple(tuple(rng.randrange(4) for _ in range(rng.randrange(2, 7)))
                      for _ in range(rng.randrange(2, 5)))
        floors = [max((k for k in range(min(len(a), len(b)) + 1) if a[:k] == b[:k]), default=0)
                  for a, b in product(lines, repeat=2)]
        count = len(lines)
        refs = tuple(rng.randint(max(floors[i*count+j] for j in range(count) if i != j), len(a))
                     for i, a in enumerate(lines))
        fixtures.append((str(index), lines, refs, rng.randint(1, 3), rng.randint(0, 5)))

    rows, exports = {}, 0
    for label, lines, refs, radius, relocated in fixtures:
        lengths = tuple(map(len, lines))
        feasible = []
        for vector in product(*(range(n + 1) for n in lengths)):
            if sum(vector) != sum(refs) or any(abs(c - r) > radius for c, r in zip(vector, refs)):
                continue
            if any(lines[i][:k] == lines[j][:k] and min(vector[i], vector[j]) < k
                   for i, j in combinations(range(len(lines)), 2)
                   for k in range(1, min(lengths[i], lengths[j]) + 1)):
                continue
            if sum(abs(c - r) for c, r in zip(vector, refs)) < 2 * relocated:
                continue
            edges = sorted((line[t], line[t+1]) for line, c in zip(lines, vector) for t in range(c-1))
            score = sum(i == 0 or x != edges[i-1] for i, x in enumerate(edges))
            feasible.append((-score, vector))
            if label == "shared_export":
                text = [[(x + pos) % 6 for pos, x in enumerate(line)] for line in lines]
                expected = [[text[i][j] if j < vector[i] else None for j in range(n)]
                            for i, n in enumerate(lengths)]
                assert export_crib(text, lengths, vector, 6) == expected
                assert all(expected[i][:2] == expected[0][:2] for i in range(len(lines)))
                exports += 1
        result = optimize(lines, lengths, refs, stop, radius, relocated)
        if feasible:
            score, vector = min(feasible)
            assert result["status"] == "OPTIMAL"
            assert (result["coverage"], tuple(result["cuts"])) == (-score, vector)
            assert recount(lines, lengths, refs, vector, radius)[0] == -score
            ties = sum(s == score for s, _ in feasible)
        else:
            assert result["status"] == "INFEASIBLE"
            ties = 0
        rows[label] = dict(status=result["status"], feasible_vectors=len(feasible),
                           optimal_vectors=ties, cuts=result["cuts"], coverage=result["coverage"])
    local = greedy(coordinated, (5, 5), (5, 3), 2)
    assert local["cuts"] == (5, 3) and rows["coordinated"]["cuts"] == [3, 5]
    assert rows["coordinated"]["coverage"] == local["new_pairs"] + 1
    assert rows["over_relocation_bound"]["status"] == "INFEASIBLE"
    assert rows["lex_ties"]["optimal_vectors"] > 1 and exports > 1
    return dict(status="PASS", cases=len(rows), feasible_cases=sum(r["feasible_vectors"] > 0 for r in rows.values()),
                vectors=sum(r["feasible_vectors"] for r in rows.values()), checked_exports=exports,
                fixtures={label: rows[label] for label, *_ in fixtures[:4]},
                coordinated_greedy=local["new_pairs"], seed=1615)


if __name__ == "__main__":
    output_arg, stop_arg, command, *args = sys.argv[1:]
    output, stop = Path(output_arg), float(stop_arg)
    path = Path(args[0]) if args else None
    configure_worker()
    limit_reads([path, output, output.with_suffix(".json.tmp")])
    if command == "toy":
        result = toy(stop)
    else:
        assert command == "optimize" and path is not None
        packet = read(path)
        assert set(packet) == {"glyphs", "lengths", "standard"}
        result = optimize(**packet, stop=stop, save=lambda record: write(output, record))
    write(output, result)
