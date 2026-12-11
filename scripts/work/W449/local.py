"""W449 follow-up 1: a stricter, atlas-fixed interval reference."""

import argparse
import json
import math
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product

from audit import EVENTS, eligible, exact_scores, load, physical_geometry
from screen import DRAWS, KEEP, MENU, RESULTS, load_panels, packet_reference, utc, write

SEED = 4492026121111
INTERVAL_CAP = 50_000
PROFILE_CAP = 250_000
PRODUCT_CAP = 2_000_000
BITS = 10
FIELD = (1 << BITS) - 1


def determinant(matrix):
    """Bareiss elimination with exact divisions over the integers."""
    if not matrix:
        return 1
    grid, last, sign = [r.copy() for r in matrix], 1, 1
    for i in range(len(grid) - 1):
        next_row = next((r for r in range(i, len(grid)) if grid[r][i]), None)
        if next_row is None:
            return 0
        if next_row != i:
            grid[i], grid[next_row] = grid[next_row], grid[i]
            sign *= -1
        pivot = grid[i][i]
        for r in range(i + 1, len(grid)):
            for c in range(i + 1, len(grid)):
                value = grid[r][c] * pivot - grid[r][i] * grid[i][c]
                grid[r][c], remainder = divmod(value, last)
                assert remainder == 0
            grid[r][i] = 0
        last = pivot
    return sign * grid[-1][-1]


def support_count(word):
    pairs = Counter(zip(word, word[1:]))
    outgoing = Counter(word[:-1])
    sink = word[-1]
    sources = sorted(set(word) - {sink})
    grid = [[(outgoing[a] if a == b else 0) - pairs[a, b] for b in sources] for a in sources]
    trees = determinant(grid)
    arrangements = math.factorial(outgoing[sink]) * math.prod(
        math.factorial(outgoing[a] - 1) for a in sources)
    parallel = math.prod(math.factorial(multiplicity) for multiplicity in pairs.values())
    result, remainder = divmod(trees * arrangements, parallel)
    assert result >= 1 and remainder == 0
    return result


def words(word, deadline):
    by_source = defaultdict(Counter)
    for a, b in zip(word, word[1:]):
        by_source[a][b] += 1
    path = [word[0]]
    steps = 0

    def extend():
        nonlocal steps
        if len(path) == len(word):
            assert path[-1] == word[-1]
            yield tuple(path)
            return
        edges = by_source[path[-1]]
        for b in edges:
            if edges[b]:
                steps += 1
                if steps % 1024 == 0 and time.monotonic() > deadline:
                    raise TimeoutError("interval enumeration time limit")
                edges[b] -= 1
                path.append(b)
                yield from extend()
                path.pop()
                edges[b] += 1

    yield from extend()


def tiny_check(deadline):
    classes = defaultdict(set)
    for n in range(1, 7):
        for word in product(range(3), repeat=n):
            key = word[0], word[-1], tuple(sorted(Counter(zip(word, word[1:])).items()))
            classes[key].add(word)
    for group in classes.values():
        sample = next(iter(group))
        assert support_count(sample) == len(group)
        assert set(words(sample, deadline)) == group
    return dict(words=sum(map(len, classes.values())), classes=len(classes))


def increment(a, b, join):
    shelf, hits = EVENTS[a][b]
    bit = BITS * ((4 * join + shelf) * 6)
    return (1 << bit) + sum(1 << (bit + BITS * (i + 1)) for i, hit in enumerate(hits) if hit)


def profile(word, positions):
    return sum(increment(word[right-1], word[right], join) for right, join in positions)


def split_tally(packed, event):
    first, second = packed, packed >> (4 * 6 * BITS)
    shift = BITS * (event + 1)
    strata, exp, var, observed, count = [], Fraction(0), Fraction(0), 0, 0
    for _ in range(4):
        w, k, n, c = first & FIELD, (first >> shift) & FIELD, second & FIELD, (second >> shift) & FIELD
        strata.append([w, k, n, c])
        if w:
            exp += Fraction(n * k, w)
            var += Fraction(n * k * (w - k), w * w)
            observed += c
            count += c + k
        first, second = first >> (6 * BITS), second >> (6 * BITS)
    delta = observed - exp
    order = ((delta > 0) - (delta < 0)) * delta**2 / var if var else None
    return dict(strata=strata, expected=exp, variance=var, observed=observed, events=count, order=order)


def selected(packed):
    rows = [split_tally(packed, event)["order"] for event in range(len(MENU))]
    available = [(abs(order), -i) for i, order in enumerate(rows) if order is not None]
    if not available:
        return None, 0
    i = -max(available)[1]
    return i, (rows[i] > 0) - (rows[i] < 0)


def intervals(geometry, positions, deadline):
    halves = [[], []]
    rows, capped = [], [False, False]
    for i, (panel, sites) in enumerate(zip(geometry, positions)):
        word = panel["word"]
        fixed = sorted(panel["protected"] | {len(word) - 1})
        original = profile(word, sites)
        profiles = 0
        only = []
        exact_support = 1
        for left, right in zip(fixed, fixed[1:]):
            segment = word[left:right+1]
            subsites = [(j-left, join) for j, join in sites if left < j <= right]
            count = support_count(segment)
            exact_support *= count
            key = profile(segment, subsites)
            if count > INTERVAL_CAP:
                capped[i >= 6] = True
                only.append(dict(left=left, right=right, support=count, cap=INTERVAL_CAP,
                                 seam_right_indices=[left+j for j, join in subsites if join]))
                profiles += key
                continue
            census = Counter()
            joins = {j: set() for j, join in subsites if join}
            if right == left + 1:
                census[profile(segment, subsites)] = 1
                for j in joins:
                    joins[j].add(tuple(segment[j-1:j+1]))
            else:
                for sequence in words(segment, deadline):
                    census[profile(sequence, subsites)] += 1
                    for j in joins:
                        joins[j].add(sequence[j-1:j+1])
                only.append(dict(left=left, right=right, support=count, scored_profiles=len(census),
                                 seams=[dict(body_right=left+j, rank_pairs=len(pairs),
                                             states=sorted(set("up" if EVENTS[a][b][1][0] else
                                                               "down" if EVENTS[a][b][1][1] else "flat"
                                                               for a, b in pairs)))
                                        for j, pairs in joins.items()]))
            assert sum(census.values()) == count
            assert key in census
            profiles += key
            if len(census) > 1 or count > 1 or key:
                halves[i >= 6].append(census)
        assert profiles == original
        rows.append(dict(panel=panel["name"], support=exact_support, intervals=only))
    return halves, rows, capped


def convolve(parts, deadline):
    result = Counter({0: 1})
    for part in sorted(parts, key=len):
        if time.monotonic() > deadline:
            raise TimeoutError("exact convolution time limit")
        if len(result) * len(part) > PRODUCT_CAP:
            raise TimeoutError(f"convolution product {len(result)} by {len(part)} exceeds cap")
        next_profiles = Counter()
        for a, m in result.items():
            for b, n in part.items():
                next_profiles[a+b] += m*n
        if len(next_profiles) > PROFILE_CAP:
            raise TimeoutError(f"{len(next_profiles)} scored profiles exceeds cap")
        result = next_profiles
    assert sum(result.values()) == math.prod(sum(part.values()) for part in parts)
    return result


def exact_tail(profiles, event, direction, threshold):
    size, ties, equal_or_above = sum(profiles.values()), 0, 0
    for packed, weight in profiles.items():
        order = None
        if event is not None and direction:
            held = split_tally(packed, event)["order"]
            if held is not None:
                order = direction * held
        ties += weight * (order == threshold)
        equal_or_above += weight * (threshold is None or (order is not None and order >= threshold))
    return equal_or_above, ties, size


def main(exact_only):
    start, tick = utc(), time.monotonic()
    report = dict(start_utc=start)
    deadline = tick + 300
    if exact_only:
        prior = load(RESULTS / "local.json")
        report["sample_from"] = "results/work/W449/local.json"
        report["sample"] = prior["sample"]
    else:
        panels = load_panels()
        words_in = [panel.word for panel in panels]
        locked = [panel.atlas | set(range(KEEP)) for panel in panels]
        positions = [panel.positions() for panel in panels]
        report["sample"], _ = packet_reference(
            words_in, random.Random(SEED), locked, positions, DRAWS, deadline, detailed=True)
    physical = physical_geometry()
    words_in = [panel["word"] for panel in physical]
    right_positions = [eligible(panel) for panel in physical]
    observed_profiles = [sum(profile(word, sites) for word, sites in
                             zip(words_in[lo:hi], right_positions[lo:hi])) for lo, hi in ((0, 6), (6, 9))]
    independent = exact_scores(words_in, right_positions)
    for order, expected in zip(observed_profiles, independent):
        assert [split_tally(order, event) for event in range(5)] == expected
    chosen, sign = selected(observed_profiles[0])
    held = split_tally(observed_profiles[1], chosen)["order"]
    threshold = sign * held if held is not None and sign else None
    try:
        report["tiny"] = tiny_check(deadline)
        halves, mobility, capped = intervals(physical, right_positions, deadline)
        report["intervals"] = mobility
        report["split_uncompressed_support"] = [
            math.prod(row["support"] for row in mobility[:6]),
            math.prod(row["support"] for row in mobility[6:])]
        if capped[1]:
            raise TimeoutError("transfer has an interval above the per-interval cap")
        held = convolve(halves[1], deadline)
        ge, ties, total = exact_tail(held, chosen, sign, threshold)
        report["exact_conditional"] = dict(held_profiles=len(held), ge=ge, ties=ties,
                                           total=total, inclusive_p=float(Fraction(ge, total)))
        if capped[0]:
            raise TimeoutError("training has intervals above the per-interval cap")
        train = convolve(halves[0], deadline)
        selectors = Counter()
        for packed, weight in train.items():
            selectors[selected(packed)] += weight
        exact, exact_ties, joint = 0, 0, 0
        for (event, direction), count in selectors.items():
            ge, ties, total = exact_tail(held, event, direction, threshold)
            exact += count * ge
            exact_ties += count * ties
            joint += count * total
        report["exact_unconditional"] = dict(training_profiles=len(train), held_profiles=len(held),
                                             ge=exact, ties=exact_ties, total=joint,
                                             inclusive_p=float(Fraction(exact, joint)),
                                             selection_weights={f"{i}:{s}": n
                                                                for (i, s), n in selectors.items()})
    except TimeoutError as error:
        report["exact_cap"] = str(error)
    report.update(end_utc=utc(), wall_seconds=time.monotonic()-tick)
    write(RESULTS / ("local_exact.json" if exact_only else "local.json"), report)
    print(json.dumps({key: value for key, value in report.items()
                      if key.startswith("exact") or key == "wall_seconds"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exact-only", action="store_true")
    main(parser.parse_args().exact_only)
