"""Extend exact stand-alone tails backward and test suffix-trained forecasts."""

import json
import random
from collections import Counter
from itertools import product
from time import perf_counter

from scripts.work.W325 import fixed_clocks, replay, screen, standalone_tails


def tail_charts(text, indices, raw, start, period, rate):
    observed = [((start + i) % period, c, (g - (start + i) * rate) % 83)
                for c, i, g in zip(text, indices, raw)]
    return ({(p, c): g for p, c, g in observed}, {(p, g): c for p, c, g in observed},
            Counter((p, c) for p, c, _ in observed))


def longest(head, body, end, rate, period, charts):
    known, reversed_chart, tail_keys = charts
    extended, reverse = known.copy(), reversed_chart.copy()
    taught = set()
    forecast_letters = set()
    forecasts = 0
    accepted = 0
    for k in range(1, min(len(head), end) + 1):
        i, c = end - k, head[-k]
        p = i % period
        glyph = (body[i] - i * rate) % 83
        key = (p, c)
        if ((key in extended and extended[key] != glyph)
                or ((p, glyph) in reverse and reverse[p, glyph] != c)):
            break
        extended[key] = glyph
        reverse[p, glyph] = c
        if key in tail_keys and key not in taught:
            taught.add(key)
            forecast_letters.add(c)
            forecasts += tail_keys[key]
        accepted += 1
    return accepted, forecasts, len(forecast_letters)


def independent(length, head, body, end, tail, indices, start, rate, period):
    assert 0 <= length <= min(end, len(head))
    points = tuple(range(end - length, end)) + tuple(start + i for i in indices)
    text = head[len(head) - length:] + tail
    cells = tuple((i % period, c, (body[i] - rate * i) % 83) for i, c in zip(points, text))
    for phase in set(p for p, _, _ in cells):
        letters = tuple(c for p, c, _ in cells if phase == p)
        glyphs = tuple(g for p, _, g in cells if phase == p)
        if fixed_clocks.head_kernel(letters) != fixed_clocks.head_kernel(glyphs):
            return None
    charts = {(p, c): g for p, c, g in cells[:length]}
    predicted = [(c, charts[p, c], g) for p, c, g in cells[length:] if (p, c) in charts]
    assert all(pred == actual for _, pred, actual in predicted)
    return len(predicted), len({c for c, _, _ in predicted})


def oracle(head, tail, indices, period, before):
    by_length = []
    for n in range(1, len(head) + 1):
        taught = {(i % period, c) for i, c in enumerate(head[-n:], -n - before)}
        exposed = [c for i, c in zip(indices, tail) if (i % period, c) in taught]
        if len(exposed) >= 4 and len(set(exposed)) >= 3:
            by_length.append(n)
    return by_length


def artificial(head, tail, indices, start, n, before, rate, period, rng):
    end = start - before
    points = tuple(range(end - n, end)) + tuple(start + i for i in indices)
    source = head[len(head) - n:] + tail
    alphabet = sorted(set(head + tail))
    tables = [dict(zip(alphabet, rng.sample(screen.LABELS, len(alphabet))))
              for _ in range(period)]
    body = [rng.randrange(83) for _ in range(start + indices[-1] + 1)]
    for i, c in zip(points, source):
        body[i] = (tables[i % period][c] + rate * i) % 83
    earlier = end - n - 1
    if n < len(head) and earlier >= 0:
        c = head[-n - 1]
        if (earlier % period, c) in {(i % period, d) for i, d in zip(points, source)}:
            body[earlier] = (tables[earlier % period][c] + rate * earlier + 1) % 83
    return body


def controls(head, tails, period):
    rng = random.Random(32510000 + period)
    supplied = []
    for v, draw in product(range(3), range(8)):
        text = "".join(tails[v])
        options = {}
        for before, gap in product((0, 3), repeat=2):
            indices = standalone_tails.offsets(tails[v], gap)
            options[before, gap] = oracle(head, text, indices, period, before)
        diagonal = ((0, 0), (3, 3))
        antidiagonal = ((0, 3), (3, 0))
        alternatives = [pair for pair in (diagonal, antidiagonal)
                        if all(options[key] for key in pair)]
        before, gap = alternatives[(draw // 2) % len(alternatives)][draw % 2]
        indices = standalone_tails.offsets(tails[v], gap)
        choices = options[before, gap]
        n = choices[(draw // 2) % len(choices)]
        start, rate = n + before + rng.randrange(0, 26), rng.randrange(83)
        body = artificial(head, text, indices, start, n, before, rate, period, rng)
        raw = tuple(body[start + i] for i in indices)
        chart = tail_charts(text, indices, raw, start, period, rate)
        end = start - before
        best, matches, diversity = longest(head, body, end, rate, period, chart)
        check = independent(best, head, body, end, text, indices, start, rate, period)
        assert check == (matches, diversity) and best >= n and matches >= 4 and diversity >= 3
        if best < min(len(head), end):
            assert independent(best + 1, head, body, end, text, indices, start, rate, period) is None
        assert independent(n, head, body, end, text, indices, start, rate, period) is not None
        supplied.append((v, before, gap, start, n, best, rate, matches, diversity))
    miniature = []
    for case in range(8):
        small_head = "".join(rng.choices("AEIJKLNPST", k=period + rng.randrange(1, 6)))
        small_tail = "".join(rng.choices("AEIJKLNPST", k=period + rng.randrange(1, 6)))
        n = rng.randrange(0, len(small_head) + 1)
        before, rate = rng.randrange(0, 4), rng.randrange(83)
        start = n + before + case % 2
        indices = tuple(range(len(small_tail)))
        body = artificial(small_head, small_tail, indices, start, n, before, rate, period, rng)
        span = tuple(body[start + i] for i in indices)
        chart = tail_charts(small_tail, indices, span, start, period, rate)
        end = start - before
        best, matches, distinct = longest(small_head, body, end, rate, period, chart)
        possibilities = [independent(i, small_head, body, end, small_tail, indices,
                                     start, rate, period)
                         for i in range(min(end, len(small_head)) + 1)]
        assert all(v is None for v in possibilities[best + 1:])
        assert all(v is not None for v in possibilities[:best + 1])
        assert possibilities[best] == (matches, distinct)
        assert all(x[0] <= y[0] and x[1] <= y[1]
                   for x, y in zip(possibilities[:best], possibilities[1:best + 1]))
        miniature.append((case, n, best, matches, distinct))
    return dict(supplied=supplied, miniature=miniature)


def observed(bodies, head, tails, period, expected):
    n_tails = Counter()
    histogram = Counter()
    exposure_by_role = Counter()
    examples = []
    for v, gap in product(range(3), range(4)):
        text = "".join(tails[v])
        indices = standalone_tails.offsets(tails[v], gap)
        pairs = standalone_tails.pair_constraints(text, indices, period)
        for panel, body in bodies.items():
            for start in range(len(body) - indices[-1]):
                raw = tuple(body[start + i] for i in indices)
                choices = standalone_tails.rates(text, indices, raw, start, period, pairs)
                n_tails[v] += len(choices)
                for rate in choices:
                    chart = tail_charts(text, indices, raw, start, period, rate)
                    for before in range(4):
                        if start < before:
                            continue
                        end = start - before
                        best, matches, diversity = longest(head, body, end, rate, period, chart)
                        checked = independent(best, head, body, end, text, indices,
                                              start, rate, period)
                        assert checked == (matches, diversity)
                        if best < min(len(head), end):
                            assert independent(best + 1, head, body, end, text, indices,
                                               start, rate, period) is None
                        histogram[v, best, matches, diversity] += 1
                        if matches >= 4 and diversity >= 3:
                            exposure_by_role[v, panel] += 1
                            if len(examples) < 40:
                                examples.append((v, panel, start, before, gap, rate,
                                                 best, matches, diversity))
    assert [n_tails[v] for v in range(3)] == expected
    return dict(exact_rate_choices=expected, suffix_geometries=sum(histogram.values()),
                lengths_and_exposure=[[k, n] for k, n in sorted(histogram.items())],
                qualifying_legs=[[k, n] for k, n in sorted(exposure_by_role.items())],
                representative_qualifiers=examples,
                qualifying_geometry_triples=standalone_tails.count_triples(exposure_by_role))


def main():
    begun = perf_counter()
    primary = json.loads((screen.OUT / "SCREEN.json").read_text(encoding="utf-8"))
    standalone = json.loads((screen.OUT / "STANDALONE_TAILS.json").read_text(encoding="utf-8"))
    head, tails, _ = replay.book_text(primary["source"])
    bodies, _ = replay.physical_data()
    results = []
    for row in standalone["periods"]:
        obs = row["observed"]
        if not obs["exact_rate_free_geometric_triples"]:
            continue
        period = row["period"]
        known = controls(head, tails, period)
        actual = observed(bodies, head, tails, period, obs["exact_leg_rate_choices"])
        results.append(dict(period=period, controls=known, observed=actual))
        print(period, actual["suffix_geometries"], actual["qualifying_legs"],
              actual["qualifying_geometry_triples"], flush=True)
    result = dict(periods=results, wall_seconds=perf_counter() - begun)
    screen.dump(screen.OUT / "HEAD_SUFFIX.json", result)
    print(result["wall_seconds"])


if __name__ == "__main__":
    main()
