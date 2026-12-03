"""Count conditional held-out power under exact disjoint interval sampling."""

from collections import Counter
from itertools import combinations, product
from math import comb, sqrt
import random
from time import perf_counter

import replay
import screen


SEEDS = range(825001, 825065)
RUNGS = (6, 8, 12, 16, 24)
N_HELD = 6
REPEATS = 12


def index(k, hits):
    return k * (k + 1) // 2 + hits


def exact_suffix(weights, span, options, k):
    start_state = (1,) + (0,) * (index(k + 1, 0) - 1)
    rows = [start_state] * (len(weights) + span)
    for pos in range(len(weights) - 1, -1, -1):
        good = weights[pos]
        if good is None:
            rows[pos] = rows[pos + 1]
            continue
        current = list(rows[pos + 1])
        future = rows[pos + span]
        for count in range(1, k + 1):
            origin = index(count - 1, 0)
            destination = index(count, 0)
            for h in range(count):
                previous = future[origin + h]
                current[destination + h] += (options - good) * previous
                current[destination + h + 1] += good * previous
        rows[pos] = tuple(current)
    return rows[0][index(k, 0):]


def exact_from_moments(weights, span, options, k):
    start_state = (1,) + (0,) * (index(k + 1, 0) - 1)
    before = [start_state] * (len(weights) + 1)
    for length, hit in enumerate(weights, 1):
        progress = before[length - 1]
        if hit is None:
            before[length] = progress
            continue
        left = before[max(0, length - span)]
        next_row = [1]
        for count in range(1, k + 1):
            previous = left[index(count - 1, 0):index(count, 0)]
            accum = progress[index(count, 0):index(count + 1, 0)]
            current = [a + options * v for a, v in zip(accum, previous + (0,))]
            for moment, value in enumerate(previous, 1):
                current[moment] += hit * value
            next_row.extend(current)
        before[length] = tuple(next_row)
    moments = before[-1][index(k, 0):]
    return tuple(sum((-1) ** (j - h) * comb(j, h) * moments[j] for j in range(h, k + 1)) for h in range(k + 1))


def toys():
    checked = 0
    for weights in product((None, 0, 1, 2), repeat=5):
        for span in (2, 3):
            for k in (1, 2):
                by_enumeration = [0] * (k + 1)
                available = [i for i, count in enumerate(weights) if count is not None]
                for chosen in combinations(available, k):
                    if any(y - x < span for x, y in zip(chosen, chosen[1:])):
                        continue
                    for bounds in product(range(2), repeat=k):
                        hits = sum(bound < weights[pos] for bound, pos in zip(bounds, chosen))
                        by_enumeration[hits] += 1
                assert tuple(by_enumeration) == exact_suffix(weights, span, 2, k) == exact_from_moments(weights, span, 2, k)
                checked += 1
    return checked


def eligible_starts(source, references):
    size = len(source) - 39
    forbidden = set()
    for recipe in references:
        start = recipe["start"]
        forbidden.update(range(max(0, start - 39), min(size, start + 40)))
    available = [pos not in forbidden for pos in range(size)]
    independent = set()
    untouched = 0
    for start in sorted([ref["start"] for ref in references] + [len(source)]):
        independent.update(range(untouched, start - 39))
        untouched = start + 40
    assert independent == {pos for pos, entry in enumerate(available) if entry}
    return available


def boundary_weights(source, available, learned):
    ordinary, changed = map(set, learned)
    usable = [False] * len(source)
    for pos in range(len(source) - 4):
        usable[pos] = set(source[pos:pos + 4]).issubset(changed) and source[pos + 4] in ordinary
    first = [sum(usable[s + b] for b in screen.BOUNDARIES) if yes else None for s, yes in enumerate(available)]

    # Independent route scans each parity and queries 12 equally spaced starts.
    prefix = [0, 0]
    for p in range(len(usable)):
        five = source[p:p + 5]
        hit = len(five) == 5 and all(c in changed for c in five[:4]) and five[4] in ordinary
        prefix.append(prefix[p] + hit)
    second = [prefix[s + 32] - prefix[s + 8] if yes else None for s, yes in enumerate(available)]
    assert first == second
    return first


def feasible_counts(available):
    size = len(available)
    ways = [[1] * (size + 40)] + [[0] * (size + 40) for _ in range(N_HELD)]
    for n in range(1, N_HELD + 1):
        for s in range(size - 1, -1, -1):
            ways[n][s] = ways[n][s + 1] + available[s] * ways[n - 1][s + 40]
    return ways


def heldout_recipes(rng, ways, available):
    rank = rng.randrange(ways[N_HELD][0])
    free = 0
    chosen = []
    for k in range(N_HELD, 0, -1):
        while rank < ways[k][free + 1]:
            free += 1
        skipped = ways[k][free + 1]
        rank -= skipped
        assert available[free] and rank < ways[k - 1][free + 40]
        chosen.append(free)
        free += 40
    assert rank == 0
    rng.shuffle(chosen)
    recipes = []
    for start in chosen:
        boundary = rng.choice(screen.BOUNDARIES)
        recipes.append({"start": start, "boundary": boundary, "interior": rng.randrange(1, boundary, 2)})
    return recipes


def records(source, charts, recipes, duration, train):
    exposed, answers = [], []
    for recipe in recipes:
        start, boundary, inside = (recipe[k] for k in ("start", "boundary", "interior"))
        text = source[start:start + 40]
        ciphertext = screen.encode(text, charts, boundary, inside, duration)
        assert ciphertext == replay.replay_cipher(text, charts, inside, boundary, duration)
        exposed.append(screen.expose(text, recipe, ciphertext, train))
        answers.append(ciphertext)
    return exposed, answers


def trial(visible, actual, learned, work):
    prediction = [screen.predict(rec, learned, 4) for rec in visible]
    assert prediction == [replay.replay_prediction(rec, 4, learned) for rec in visible]
    positions = [screen.grade_preds({"plain": rec["plain"], "printed": seen}, pred) for rec, seen, pred in zip(visible, actual, prediction)]
    grade = screen.tally(positions, learned is not None)
    assert grade == replay.window_grading(visible, prediction, actual, learned)
    work["prediction_positions"] += 240
    return grade["hits"] >= 4


def run():
    started = perf_counter()
    source = screen.verse()
    cases = {}
    work = Counter({"toy_interval_distribution_checks": toys()})
    totals = {mode: Counter() for mode in ("adaptive", "fixed_16")}
    selections = Counter()
    for seed in SEEDS:
        charts, refs = screen.draw(source, seed, 24)
        available = eligible_starts(source, refs)
        sampling = feasible_counts(available)
        ref_inputs = {law: records(source, charts, refs, duration, True)[0] for law, duration in screen.LAWS.items()}
        fits = {law: {n: screen.fit(rows[:n], 4) for n in RUNGS} for law, rows in ref_inputs.items()}
        for law, rows in ref_inputs.items():
            for n in RUNGS:
                assert fits[law][n] == replay.relation_fit(rows[:n], 4)
                work["fitted_packet_prefixes"] += 1
        counts = {}
        for n in RUNGS:
            weights = boundary_weights(source, available, fits["four"][n])
            counts[n] = exact_suffix(weights, 40, 12, N_HELD)
            assert counts[n] == exact_from_moments(weights, 40, 12, N_HELD)
            assert all(value >= 0 for value in counts[n])
            assert sum(counts[n]) == sampling[N_HELD][0] * 12 ** N_HELD
            work["exact_probability_pairs"] += 1
        assert len({sum(row) for row in counts.values()}) == 1
        denominator = sum(counts[6])
        passes = {n: sum(row[4:]) for n, row in counts.items()}
        assert list(passes.values()) == sorted(passes.values())
        selected = next((n for n in RUNGS if 4 * passes[n] >= 3 * denominator), 24)
        fallback = 4 * passes[selected] < 3 * denominator
        selections["fallback_24" if fallback else str(selected)] += 1
        rng = random.Random(seed ^ 0x825660)
        outcomes = {mode: Counter() for mode in totals}
        for _ in range(REPEATS):
            recipes = heldout_recipes(rng, sampling, available)
            for law, duration in screen.LAWS.items():
                visible, actual = records(source, charts, recipes, duration, False)
                for mode, count in (("adaptive", selected), ("fixed_16", 16)):
                    outcomes[mode][law] += trial(visible, actual, fits[law][count], work)
        for mode, result in outcomes.items():
            totals[mode].update(result)
        cases[seed] = {
            "available_interval_starts": sum(available), "placement_and_boundary_choice_count": denominator,
            "counts_by_rung": counts, "selected": selected, "fallback": fallback, "outcomes": outcomes,
        }

    def summarize(mode):
        tries = REPEATS * len(SEEDS)
        probabilities = []
        for case in cases.values():
            count = case["selected"] if mode == "adaptive" else 16
            probabilities.append(sum(case["counts_by_rung"][count][4:]) / case["placement_and_boundary_choice_count"])
        expected = sum(probabilities) / len(probabilities)
        se = sqrt(REPEATS * sum(p * (1 - p) for p in probabilities)) / tries
        observed = totals[mode]["four"] / tries
        success = (totals[mode]["four"] >= 576 and totals[mode]["one"] <= 96 and totals[mode]["persistent"] <= 96)
        return {"expected": expected, "observed": observed, "conditional_se": se, "outcomes": totals[mode],
                "forecast_audit_passed": abs(observed - expected) <= max(.05, 4 * se), "target_met": success}

    summaries = {mode: summarize(mode) for mode in totals}
    screen.write(screen.RESULTS / "conditional_power.json", {
        "summaries": summaries, "selected_counts": selections, "work_replayed": work, "seed_cases": cases,
        "seeds": [SEEDS.start, SEEDS.stop - 1], "holds_per_seed": REPEATS,
        "runtime_seconds": round(perf_counter() - started, 6), "recipe": "python3 -B scripts/work/W082/conditional_power.py",
    })
    print({"summaries": summaries, "selected_counts": dict(selections), "work_replayed": dict(work)})


if __name__ == "__main__":
    run()
