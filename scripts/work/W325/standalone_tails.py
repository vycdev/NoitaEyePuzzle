"""Compatibility of the three exact W325 continuations with the formula omitted."""

import json
import math
import random
from collections import Counter
from itertools import permutations, product
from time import perf_counter

from scripts.work.W325 import additive_clock, fixed_clocks, replay, screen


ALL_RATES = (1 << 83) - 1


def offsets(tail, gap):
    a, b = map(len, tail)
    return tuple(range(a)) + tuple(range(a + gap, a + gap + b))


def pair_constraints(text, indices, period):
    return tuple((i, j, text[i] == text[j], additive_clock.INVERSES[indices[j] - indices[i]])
                 for j, b in enumerate(indices) for i in range(j)
                 if b % period == indices[i] % period)


def mask_from_pairs(raw, pairs):
    allowed = ALL_RATES
    for i, j, equal, inv in pairs:
        rate = (raw[j] - raw[i]) * inv % 83
        bit = 1 << rate
        allowed &= bit if equal else ALL_RATES ^ bit
        if not allowed:
            break
    return allowed


def chart_fits(text, indices, raw, start, period, rate):
    chart, reverse = {}, {}
    for c, i, observed in zip(text, indices, raw):
        x = (start + i) % period
        glyph = (observed - rate * (start + i)) % 83
        if ((x, c) in chart and chart[x, c] != glyph
                or (x, glyph) in reverse and reverse[x, glyph] != c):
            return False
        chart[x, c] = glyph
        reverse[x, glyph] = c
    return True


def rates(text, indices, raw, start, period, pairs):
    first = next((p for p in pairs if p[2]), None)
    possible = screen.LABELS
    if first is not None:
        i, j, _, inv = first
        possible = ((raw[j] - raw[i]) * inv % 83,)
    legal = tuple(r for r in possible if chart_fits(text, indices, raw, start, period, r))
    assert sum(1 << r for r in legal) == mask_from_pairs(raw, pairs)
    return legal


def audit(text, indices, raw, start, period, rate):
    phases = [(start + i) % period for i in indices]
    corrected = [(g - (start + i) * rate) % 83 for i, g in zip(indices, raw)]
    for phase in set(phases):
        letters = "".join(c for c, p in zip(text, phases) if p == phase)
        glyphs = [g for g, p in zip(corrected, phases) if p == phase]
        replay.read_exact(letters, glyphs, 1, 0)
    assert tuple((g + (start + i) * rate) % 83 for i, g in zip(indices, corrected)) == raw
    return len(text)


def controls(tails, period):
    rng = random.Random(3259000 + period)
    rows = []
    for v, gap, replicate in product(range(3), range(4), range(2)):
        text = "".join(tails[v])
        indices = offsets(tails[v], gap)
        pairs = pair_constraints(text, indices, period)
        assert pairs
        start, rate = rng.randrange(1, 80), rng.randrange(83)
        letters = sorted(set(text))
        tables = [dict(zip(letters, rng.sample(screen.LABELS, len(letters))))
                  for _ in range(period)]
        raw = tuple((tables[(start + i) % period][c] + (start + i) * rate) % 83
                    for c, i in zip(text, indices))
        legal = rates(text, indices, raw, start, period, pairs)
        assert rate in legal
        audit(text, indices, raw, start, period, rate)
        i, j, equal, _ = pairs[0]
        damaged = list(raw)
        old = tables[(start + indices[i]) % period][text[i]]
        wrong = (old + 1) % 83 if equal else old
        damaged[j] = (wrong + (start + indices[j]) * rate) % 83
        assert damaged[j] != raw[j]
        assert rate not in rates(text, indices, damaged, start, period, pairs)
        rows.append((v, gap, replicate, start, rate, len(legal), indices[j]))
    return rows


def count_triples(by_body):
    forward = sum(math.prod(by_body[v, panel] for v, panel in enumerate(panels))
                  for panels in permutations(replay.BODY_ORDER, 3))
    counts = {0: 1}
    for panel in replay.BODY_ORDER:
        fresh = counts.copy()
        for mask, n in counts.items():
            for v in range(3):
                if not mask & (1 << v):
                    dest = mask | (1 << v)
                    fresh[dest] = fresh.get(dest, 0) + n * by_body[v, panel]
        counts = fresh
    assert forward == counts[7]
    return forward


def eyes(bodies, physical, tails, period):
    role_counts, raw_counts, rate_counts = Counter(), Counter(), Counter()
    examples = {}
    scans = checked = 0
    for v, gap in product(range(3), range(4)):
        text = "".join(tails[v])
        indices = offsets(tails[v], gap)
        pairs = pair_constraints(text, indices, period)
        for panel, body in bodies.items():
            for start in range(len(body) - indices[-1]):
                current = tuple(body[start + i] for i in indices)
                scans += 1
                allowed = rates(text, indices, current, start, period, pairs)
                if not allowed:
                    continue
                role_counts[v, panel] += 1
                assert current == tuple(physical[panel][start + i + 1]["value"] for i in indices)
                for rate in allowed:
                    checked += audit(text, indices, current, start, period, rate)
                    if rate == 0:
                        raw_counts[v, panel] += 1
                    rate_counts[v, panel, rate] += 1
                    examples.setdefault((v, panel), (start, gap, rate))
    rate_weighted = Counter()
    for (v, panel, _), n in rate_counts.items():
        rate_weighted[v, panel] += n
    common = 0
    for rate in screen.LABELS:
        common += count_triples(Counter({(v, p): rate_counts[v, p, rate]
                                        for v, p in product(range(3), bodies)}))
    return dict(single_leg_geometries=scans, replayed_cells=checked,
                exact_raw_legs=[sum(n for (k, _), n in raw_counts.items() if k == v) for v in range(3)],
                exact_rate_free_geometries=[sum(n for (k, _), n in role_counts.items() if k == v)
                                            for v in range(3)],
                exact_leg_rate_choices=[sum(n for (k, _), n in rate_weighted.items() if k == v)
                                        for v in range(3)],
                rates_by_body_and_variant=[[k, n] for k, n in sorted(rate_counts.items())],
                examples=[[k, coords] for k, coords in examples.items()],
                exact_raw_triples=count_triples(raw_counts),
                exact_rate_free_geometric_triples=count_triples(role_counts),
                exact_triples_with_rate_choices=count_triples(rate_weighted),
                exact_common_rate_triples=common)


def main():
    begun = perf_counter()
    base = json.loads((screen.OUT / "SCREEN.json").read_text(encoding="utf-8"))
    _, tails, _ = replay.book_text(base["source"])
    bodies, frames = replay.physical_data()
    summaries = []
    for period in fixed_clocks.PERIODS:
        control = controls(tails, period)
        observed = eyes(bodies, frames, tails, period)
        summaries.append(dict(period=period, controls=control, observed=observed))
        print(period, observed["exact_raw_legs"], observed["exact_rate_free_geometries"],
              observed["exact_rate_free_geometric_triples"], flush=True)
    result = dict(periods=summaries, wall_seconds=perf_counter() - begun)
    screen.dump(screen.OUT / "STANDALONE_TAILS.json", result)
    print(result["wall_seconds"])


if __name__ == "__main__":
    main()
