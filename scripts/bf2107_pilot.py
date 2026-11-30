"""Matched probes and extrapolation for the bank-free opening search."""
from collections import Counter, defaultdict
from math import log2, prod
from random import Random
from statistics import median
from time import process_time_ns

from bf2107_runtime import PILOT_SEED, WORK, check, cpu
from bf2107_search import SPACE, Refuter, canonical, rank, structural_counts
from cd2089_banks import tree_ok
from ft1578_runtime import pin, write

DEPTHS = (5, 10, 15, 20, 30)
PARTICLES = 24
REPEATS = 3
DEV_CPU = 2400
EYE_CPU = 40 * 2 * 3600


def shuffle(glyphs, seed, geometry):
    """Use an independently chosen glyph permutation at each clock position."""
    rng = Random(seed)
    out = [[] for _ in glyphs]
    for t in range(max(map(len, glyphs))):
        active = [(b, row[t]) for b, row in enumerate(glyphs) if t < len(row)]
        for _ in range(1000):
            mapping = rng.sample(range(83), 83)
            if all(t == 0 or mapping[g] != out[b][-1] for b, g in active):
                break
        else:
            raise ValueError("No zero-double column permutation")
        for b, g in active:
            out[b].append(mapping[g])
    assert tree_ok(out, geometry)
    assert all(a != b for row in out for a, b in zip(row, row[1:]))
    assert any(a[:30] != b[:30] for a, b in zip(glyphs, out, strict=True))
    return out


def test_siblings(tree, lexicon, true, planted, matched):
    counts = defaultdict(Counter)
    details = []
    used = 0
    for i, a in enumerate(true):
        depth = tree.depths[i]
        head = true[:i]
        order = lexicon.order(tree, head, used)
        used += a == used and a != SPACE
        assert planted(head + bytes([a])) == 0, (depth, i)
        if depth not in DEPTHS:
            continue
        control_parent = matched(head) == 0
        for b in order:
            if a == b:
                continue
            child = head + bytes([b])
            is_space = (a == SPACE) != (b == SPACE)
            kind = "space" if is_space else "equality"
            start = process_time_ns()
            p = planted(child)
            middle = process_time_ns()
            m = matched(child)
            end = process_time_ns()
            elapsed = (middle - start, end - middle)
            counts[depth].update({f"{kind}_tested": 1, "wrong": 1, "true_refuted_wrong": bool(p),
                                  "shuffle_refuted_wrong": bool(m), f"true_{kind}": bool(p),
                                  f"shuffle_{kind}": bool(m), "control_parent_survived": control_parent,
                                  "true_refuted_wrong_matched_parents": bool(p) and control_parent,
                                  "shuffle_refuted_wrong_matched_parents": bool(m) and control_parent,
                                  "true_ns": elapsed[0], "shuffle_ns": elapsed[1]})
            details.append([i, b, p, m, control_parent, *elapsed])
    return {d: dict(row) for d, row in counts.items()}, details


def frontier(tree, lexicon, refute, rng, target=None, earlier=None):
    """Estimate surviving population and work at each cell by resampling."""
    mass = 1.0 if target is None else 0.0
    sample = [(b"", 0)] if target is None else []
    exact_used = 0
    total_calls = total_cpu = 0.0
    steps = []
    for i, depth in enumerate(tree.depths):
        check()
        population = Counter(sample)
        next_states, weights = [], []
        trials_cpu = trials = expected_calls = 0
        unit = mass / len(sample) if sample else 0
        for (prefix, used), copies in population.items():
            started = process_time_ns()
            order = lexicon.order(tree, prefix, used)
            accepted = []
            for a in order:
                child = prefix + bytes([a])
                if refute(child) == 0:
                    accepted.append((child, used + (a == used and a != SPACE)))
            trials_cpu += process_time_ns() - started
            trials += len(order)
            expected_calls += unit * copies * len(order)
            next_states.extend(accepted)
            weights.extend([unit * copies] * len(accepted))

        # For a rank-conditioned search the true spine is an exact stratum.
        # Earlier siblings spawn new subtrees; the true child costs a call too.
        if target is not None:
            prefix = target[:i]
            started = process_time_ns()
            order = lexicon.order(tree, prefix, exact_used)
            assert order[:order.index(target[i])] == earlier[i]
            tested = 0
            for a in (*earlier[i], target[i]):
                child = prefix + bytes([a])
                survives = refute(child) == 0
                if a == target[i]:
                    assert survives
                elif survives:
                    next_states.append((child, exact_used + (a == exact_used and a != SPACE)))
                    weights.append(1.0)
                tested += 1
            exact_used += target[i] == exact_used and target[i] != SPACE
            trials_cpu += process_time_ns() - started
            trials += tested
            expected_calls += tested

        mass = sum(weights)
        sample = rng.choices(next_states, weights=weights, k=PARTICLES) if weights else []
        unit_cpu = trials_cpu / (trials * 1e9) if trials else 0
        total_calls += expected_calls
        total_cpu += expected_calls * unit_cpu
        steps.append(dict(depth=depth, calls=expected_calls, survivors=mass, total_calls=total_calls,
                          total_cpu_s=total_cpu, unit_cpu_s=unit_cpu, sampled_parents=len(population),
                          sampled_calls=trials, distinct_sample=len(set(sample))))
    return steps


def shape(tree):
    count = structural_counts(tree)
    points = []
    masks = 1
    for i, depth in enumerate(tree.depths):
        if i + 1 == len(tree.parents) or tree.parents[i + 1] != tree.parents[i]:
            masks *= len(tree.siblings[i]) + 2
        if depth in DEPTHS and (i + 1 == len(tree.parents) or tree.depths[i + 1] != depth):
            leaves = count(0, 0, i + 1)
            points.append(dict(depth=depth, cells=i + 1, opening_patterns=str(leaves),
                               masks=str(masks), space_bits=log2(masks),
                               equality_bits=log2(leaves) - log2(masks)))
    return points, count


def project_case(index, name, tree, geometry, lexicon, suffix, glyphs, truth):
    start = cpu()
    seed = PILOT_SEED + 100 * index
    shuffled = shuffle(glyphs, seed, geometry)
    true = canonical(tree.gather(truth), SPACE)
    refute = Refuter(tree, glyphs)
    control = Refuter(tree, shuffled)
    exact_rank, earlier = rank(tree, lexicon, suffix, true)
    matched, proposals = test_siblings(tree, lexicon, true, refute, control)
    before_truth = [frontier(tree, lexicon, refute, Random(seed + trial + 1), true, earlier)
                    for trial in range(REPEATS)]
    full = [frontier(tree, lexicon, refute, Random(seed + trial + 11)) for trial in range(REPEATS)]

    def aggregate(rows):
        snapshots = {}
        for i, depth in enumerate(tree.depths):
            if depth in DEPTHS and (i + 1 == len(tree.parents) or tree.depths[i + 1] != depth):
                snapshots[depth] = {field: median(trial[i][field] for trial in rows)
                                    for field in ("survivors", "calls", "total_calls", "total_cpu_s",
                                                  "distinct_sample")}
        costs = [trial[-1]["total_cpu_s"] for trial in rows]
        return dict(snapshots=snapshots, cpu_s=median(costs), replicate_cpu_s=costs,
                    extinct_samples=sum(trial[-1]["distinct_sample"] == 0 for trial in rows))

    details = WORK / f"{name}-pilot.json"
    write(details, dict(seed=seed, shuffled=shuffled, pattern=true.hex(), matched=proposals,
                        earlier_choices=earlier, before_truth=before_truth, full=full))
    return dict(safety=len(true), lexicon_rank=str(exact_rank), matched=matched, before_truth=aggregate(before_truth),
                full=aggregate(full), trace=pin(details), cpu_s=round(cpu() - start, 6))
