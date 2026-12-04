"""W216 follow-up G: chart-free constant-cycle consistency certificates."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from random import Random
from time import perf_counter

from advances import rotating_null
from replay import HOLDOUT, LENGTHS, NAMES, RANKS, TRAIN, core_positions
from screen import MENU, ORDERS, OUT, PAIRS, fill_body, read_csv, shuffle_bodies, without_frame, write_json


def signature(tape):
    first = {}
    return tuple(first.setdefault(glyph, i) for i, glyph in enumerate(tape))


def equation(*terms):
    row = Counter()
    for variable, coefficient in terms:
        row[variable] += coefficient
    return {variable: value for variable, value in row.items() if value}


class Echelon:
    def __init__(self, modulus):
        self.modulus = modulus
        self.pivots = {}

    def reduce(self, row, rhs):
        mod = self.modulus
        row = {key: value % mod for key, value in row.items() if value % mod}
        for variable in sorted(self.pivots):
            factor = row.get(variable, 0)
            if factor:
                coefficients, target = self.pivots[variable]
                rhs -= factor * target
                for other, value in coefficients.items():
                    trailing = (row.get(other, 0) - factor * value) % mod
                    if trailing:
                        row[other] = trailing
                    else:
                        row.pop(other, None)
        return row, rhs % mod

    def add(self, row, rhs):
        row, rhs = self.reduce(row, rhs)
        if not row:
            return rhs == 0
        pivot = min(row)
        factor = pow(row[pivot], -1, self.modulus)
        self.pivots[pivot] = ({var: val * factor % self.modulus for var, val in row.items()},
                              rhs * factor % self.modulus)
        return True

    def forced(self, row, rhs):
        return self.reduce(row, rhs) == ({}, 0)


def common_kernel(rows):
    return len({signature(row) for row in rows}) == 1


def check(rows, points, modulus=83):
    if not common_kernel(rows):
        return "raw equality"
    base = rows[0]
    basis = Echelon(modulus)
    for position, row in enumerate(rows[1:]):
        phase = modulus + position
        for g, g0 in zip(row, base):
            if not basis.add(equation((g, 1), (g0, -1), (phase, -1)), 0):
                return "inconsistent"
    first = {}
    for (time, letter), glyph in zip(points, base):
        t0, g0 = first.setdefault(letter, (time, glyph))
        if not basis.add(equation((glyph, 1), (g0, -1)), time - t0):
            return "inconsistent"
    labels = sorted({glyph for row in rows for glyph in row})
    for left, right in combinations(labels, 2):
        if basis.forced(equation((left, 1), (right, -1)), 0):
            return "raw collision"
    for (ta, ga), (tb, gb) in combinations(first.values(), 2):
        if basis.forced(equation((ga, 1), (gb, -1)), ta - tb):
            return "letter collision"
    return "unresolved"


def dense_reduce(matrix, width, modulus):
    pivot_row = 0
    leader = []
    for col in range(width):
        choice = next((i for i in range(pivot_row, len(matrix)) if matrix[i][col] % modulus), None)
        if choice is None:
            continue
        matrix[pivot_row], matrix[choice] = matrix[choice], matrix[pivot_row]
        scale = pow(matrix[pivot_row][col] % modulus, -1, modulus)
        normalized = [value * scale % modulus for value in matrix[pivot_row]]
        matrix[pivot_row] = normalized
        for i, row in enumerate(matrix):
            if i != pivot_row and row[col]:
                matrix[i] = [(x - row[col] * y) % modulus for x, y in zip(row, normalized)]
        leader.append((col, normalized))
        pivot_row += 1
    return leader, any(row[-1] % modulus for row in matrix[pivot_row:])


def replay_equations(rows, points, modulus=83):
    # This route retains independent letter-coordinate columns.
    if any((rows[0][i] == rows[0][j]) != (row[i] == row[j])
           for row in rows[1:] for i, j in combinations(range(len(points)), 2)):
        return "raw equality"
    symbols = sorted({glyph for row in rows for glyph in row})
    glyphs = dict(zip(symbols, range(len(symbols))))
    letters = sorted(set(letter for _, letter in points))
    slots = dict(zip(letters, range(len(glyphs), len(glyphs) + len(letters))))
    start = len(glyphs) + len(slots)
    width = start + len(rows) - 1
    matrix = []
    for panel, row in enumerate(rows):
        for (t, letter), glyph in zip(points, row):
            coefficients = [0] * (width + 1)
            coefficients[glyphs[glyph]] = 1
            coefficients[slots[letter]] = modulus - 1
            if panel:
                coefficients[start + panel - 1] = modulus - 1
            coefficients[-1] = t % modulus
            matrix.append(coefficients)
    leader, inconsistent = dense_reduce(matrix, width, modulus)
    if inconsistent:
        return "inconsistent"

    def equals(a, b):
        row = [0] * (width + 1)
        row[a] = 1
        row[b] = modulus - 1
        for pivot, equation_row in leader:
            if row[pivot]:
                row = [(x - row[pivot] * y) % modulus for x, y in zip(row, equation_row)]
        return not any(row)

    if any(equals(a, b) for a, b in combinations(glyphs.values(), 2)):
        return "raw collision"
    if any(equals(a, b) for a, b in combinations(slots.values(), 2)):
        return "letter collision"
    return "unresolved"


def brute_small(rows, points, modulus):
    for ordered in permutations(range(1, modulus)):
        rank = (0, *ordered)
        base = tuple((rank[g] - t) % modulus for (t, _), g in zip(points, rows[0]))
        chart = dict(zip((letter for _, letter in points), base))
        if len(set(chart.values())) != len(chart):
            continue
        if not all(chart[letter] == value for (_, letter), value in zip(points, base)):
            continue
        # The first literal position determines a candidate phase in each other row.
        offsets = [[(rank[g] - t - chart[letter]) % modulus for (t, letter), g in zip(points, row)]
                   for row in rows[1:]]
        if all(len(set(values)) == 1 for values in offsets):
            return True
    return False


def toy_checks(rng):
    outcomes = Counter()
    for index in range(128):
        p = (3, 5, 7)[index % 3]
        count = rng.randint(3, 7)
        times = sorted(rng.sample(range(11), count))
        labels = rng.choices("ABC"[:p], k=count)
        points = tuple(zip(times, labels))
        if index % 2:
            chart_letters = sorted(set(labels))
            chart = dict(zip(chart_letters, rng.sample(range(p), len(chart_letters))))
            order = rng.sample(range(p), p)
            phases = [0, rng.randrange(p), rng.randrange(p)]
            rows = tuple(tuple(order[(t + chart[letter] + phase) % p] for t, letter in points)
                         for phase in phases)
            if index % 4 == 3:
                edit = rng.randrange(count)
                changed = list(rows[-1])
                changed[edit] = (changed[edit] + 1) % p
                rows = (*rows[:-1], tuple(changed))
        else:
            rows = tuple(tuple(rng.choices(range(p), k=count)) for _ in range(3))
        exact = brute_small(rows, points, p)
        verdict = check(rows, points, p)
        assert verdict == replay_equations(rows, points, p)
        assert not exact or verdict == "unresolved"
        outcomes[verdict, exact] += 1
    return [[status, exact, count] for (status, exact), count in sorted(outcomes.items())]


def build_geometry(cores):
    geometry = {}
    for order, rows in MENU.items():
        settings = []
        for step, g1, g2, trailing, points, _ in rows:
            if step:
                continue
            eligible = [name for name in HOLDOUT
                        if sum(LENGTHS[NAMES.index(name)] - 40 + t not in cores[name]
                               for t, _ in points) >= 8]
            if len(eligible) >= 2:
                settings.append(((g1, g2, trailing), points, tuple(combinations(eligible, 2))))
        geometry[order] = settings
    return geometry


def census(bodies, geometry, audit=False):
    tails = {name: body[-40:] for name, body in bodies.items()}
    fits = {}
    for order, layouts in geometry.items():
        counts = Counter()
        near = []
        for gaps, points, hold_pairs in layouts:
            words = {name: tuple(tail[t] for t, _ in points) for name, tail in tails.items()}
            fingerprints = {name: signature(word) for name, word in words.items()}
            for hold_a, hold_b in hold_pairs:
                if tails[hold_a][points[0][0]:] == tails[hold_b][points[0][0]:]:
                    counts["identical holdout tail"] += len(PAIRS)
                    continue
                for first, second in PAIRS:
                    selected = first, second, hold_a, hold_b
                    if len({fingerprints[name] for name in selected}) != 1:
                        counts["raw equality"] += 1
                        continue
                    observations = tuple(words[name] for name in selected)
                    status = check(observations, points)
                    counts[status] += 1
                    if audit:
                        assert replay_equations(observations, points) == status
                    near.append([gaps, selected, status])
        total = sum(len(pairs) * len(PAIRS) for _, _, pairs in layouts)
        assert sum(counts.values()) == total
        fits[order] = {"total": total, "counts": dict(counts), "same_pattern": near}
    return fits


def plants(geometry, rng):
    receipts = []
    for index, order in product(range(12), ORDERS):
        eligible = geometry[order]
        gaps, points, held_pairs = eligible[index * 3 % len(eligible)]
        held = held_pairs[0]
        training = PAIRS[index]
        involved = (*training, *held)
        order_of_glyphs = rng.sample(RANKS, len(RANKS))
        phase = dict(zip(involved, rng.sample(RANKS, len(involved))))
        letters = sorted({letter for _, letter in points})
        for _ in range(10_000):
            chart = dict(zip(letters, rng.sample(RANKS, len(letters))))
            outlined = {t: (chart[letter] + t) % 83 for t, letter in points}
            if all(outlined.get(t + 1) != c for t, c in outlined.items()):
                break
        else:
            raise RuntimeError("no supplied single-cycle chart")
        bodies = {}
        for name, n in zip(NAMES, LENGTHS):
            prescribed = {0: 66}
            if name in involved:
                for t, rank in outlined.items():
                    prescribed[n - 40 + t] = order_of_glyphs[(rank + phase[name]) % 83]
            bodies[name] = fill_body(rng, n, prescribed)
        study = census(bodies, geometry, audit=True)
        assert [gaps, involved, "unresolved"] in study[order]["same_pattern"]
        for name in involved:
            for t, letter in points:
                glyph = bodies[name][-40 + t]
                assert (order_of_glyphs.index(glyph) - phase[name] - t) % 83 == chart[letter]
        receipts.append({"order": order, "gaps": gaps, "bodies": involved})
    return receipts


def nulls(bodies, geometry, seed, rotate):
    rng = Random(seed)
    scores = Counter()
    stages = Counter()
    for _ in range(399):
        sample = rotating_null(bodies, rng) if rotate else shuffle_bodies(bodies, rng, False)[0]
        tested = census(sample, geometry)
        scores[sum(row["counts"].get("unresolved", 0) for row in tested.values())] += 1
        stages[sum(len(row["same_pattern"]) for row in tested.values())] += 1
    return {"unresolved_counts": dict(scores), "matching_pattern_counts": dict(stages), "seed": seed}


def main():
    start = perf_counter()
    rng = Random(2161221)
    geometry = build_geometry(core_positions())
    toys = toy_checks(rng)
    controls = plants(geometry, rng)
    bodies = without_frame(read_csv(False))
    eye = census(bodies, geometry, audit=True)
    print(eye, flush=True)
    write_json(OUT / "cycle_filter.json", {
        "eye": eye, "toys": toys, "plants": controls,
        "nulls": {"histogram": nulls(bodies, geometry, 2161222, False),
                  "rotation": nulls(bodies, geometry, 2161223, True)},
        "seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
