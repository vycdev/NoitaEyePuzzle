"""Fixed follow-up menu for all-distinct tiles and equal separators."""

import random
from collections import Counter
from time import perf_counter

from replay import compare_arrows, equality_prefixes, physical_input
from screen import (
    ALPHABET, LENGTHS, NULL_COUNT, PANELS, PREFIX, WIDTHS, dump, encode, fingerprints,
    legal_draw, match, no_double_carrier, no_doubles, positive_composition, read_eyes, shuffles,
)

MENU = {
    "A": [(width, 0) for width in WIDTHS],
    "B": [(width, gap) for gap in range(1, 5) for width in range(6, 38)]
         + [(width, 0) for width in (6, 7, 35, 36, 37)],
}
POINTERS = range(6, 38)


def tile_slices(body, start, width, gap):
    pitch = width + gap
    return tuple(body[lo:lo + width] for lo in (start, start + pitch, start + 2 * pitch))


def footprint(start, width, gap):
    return {start + j * (width + gap) + i for j in range(3) for i in range(width)}


def union_score(rows, audit):
    if audit:
        sets = [footprint(s, w, g) for s, w, g, _ in rows]
        todo = set(range(len(rows)))
        count = 0
        while todo:
            frontier = {todo.pop()}
            cluster = set()
            while frontier:
                cluster.update(frontier)
                added = {j for j in todo if any(sets[i] & sets[j] for i in frontier)}
                todo.difference_update(added)
                frontier = added
            count += any(rows[i][-1] for i in cluster)
        return count
    components = []
    for start, width, gap, passed in rows:
        bit_tile = (1 << width) - 1
        mask = sum(bit_tile << (start + j * (width + gap)) for j in range(3))
        others = []
        for existing, call in components:
            if mask & existing:
                mask |= existing
                passed |= call
            else:
                others.append((existing, call))
        components = others + [(mask, passed)]
    return sum(call for _, call in components)


def scan(bodies, detail=False, audit=False):
    totals = {arm: Counter() for arm in MENU}
    panel_rows = {arm: {} for arm in MENU}
    for panel, body in zip(PANELS, bodies):
        cache = equality_prefixes(body, PREFIX, POINTERS) if audit else fingerprints(body, POINTERS, PREFIX)
        for arm, menu in MENU.items():
            counts = Counter()
            held_hist = Counter()
            eligible = []
            gap_counts = {}
            for width, gap in menu:
                step = width + gap
                span = 3 * width + 2 * gap
                for pos in range(PREFIX, len(body) - span + 1):
                    counts["menu"] += 1
                    if audit:
                        forms = [cache[pos + j * step][width] for j in range(3)]
                    else:
                        forms = [cache[pos + j * step][:width] for j in range(3)]
                    if not (forms[0] == forms[1] == forms[2]):
                        continue
                    counts["common_shape"] += 1
                    if audit:
                        mask = forms[0]
                        ties = sum(
                            bool(mask & (((1 << j) - 1) << (j * (j - 1) // 2)))
                            for j in range(1, width)
                        )
                    else:
                        ties = width - max(forms[0]) - 1
                    a, b, c = tile_slices(body, pos, width, gap)
                    held = len(set(a) & set(b))
                    held_hist[held] += 1
                    hits = gap_counts.setdefault(gap, Counter())
                    hits["common_shape"] += 1
                    if (arm == "A" and ties) or (arm == "B" and ties < 3):
                        continue
                    counts["shape_guard"] += 1
                    hits["shape_guard"] += 1
                    if held < 3:
                        continue
                    counts["eligible"] += 1
                    hits["eligible"] += 1
                    if audit:
                        arrows = compare_arrows(a, b, c)
                        passed = arrows["pass"]
                        assert held == len(arrows["held"])
                    else:
                        predictions, forward, inverse = match(a, b, c)
                        assert held == len(predictions)
                        passed = not (forward or inverse)
                        arrows = {
                            "held": list(map(list, predictions)), "forward": list(map(list, forward)),
                            "inverse": list(map(list, inverse)), "pass": passed,
                        }
                    counts["pass"] += passed
                    hits["pass"] += passed
                    eligible.append((pos, width, gap, passed, ties, arrows))
            components = union_score([row[:4] for row in eligible], audit)
            counts["components"] = components
            counts["panel_calls"] = int(components > 0)
            totals[arm].update(counts)
            if detail:
                panel_rows[arm][panel] = {
                    "counts": dict(counts), "held_hist": dict(held_hist),
                    "gaps": {gap: dict(rows) for gap, rows in gap_counts.items()}, "eligible": eligible,
                }
    scores = {arm: dict(rows) for arm, rows in totals.items()}
    return scores, panel_rows


def chart_tiles(template, charts):
    return tuple(encode(template, chart) for chart in charts)


def overlay(tiles, spacers):
    return tiles[0] + spacers[0] + tiles[1] + spacers[1] + tiles[2]


def cases(index, arm):
    rng = random.Random(36551000 + 100 * index + arm)
    cycle = rng.sample(ALPHABET, len(ALPHABET))
    perm = dict(zip(cycle, cycle[1:] + cycle[:1]))
    positive = [no_double_carrier(length, rng) for length in LENGTHS]
    adverse = positive[:]
    targets = []
    used = set()
    for j, width in enumerate((8 + index, 34 - index)):
        gap = 1 + (index + j) % 4 if arm else 0
        length = 3 * width + 2 * gap
        panels = ((index + 4 * j + offset) % 9 for offset in range(9))
        p = next(p for p in panels if p not in used and LENGTHS[p] >= PREFIX + length)
        used.add(p)
        start = rng.randrange(PREFIX, LENGTHS[p] - length + 1)
        excess = min(3 + (index + j) % 5, width - 4) if arm else 0
        d = width - excess
        overlap = 3 + (2 * index + j) % (d - 3)
        tokens = list(range(d)) + rng.choices(range(d), k=excess)
        template = legal_draw(lambda: rng.sample(tokens, len(tokens)), no_doubles)
        runs = positive_composition(d, d - overlap, rng)
        gaps = positive_composition(len(ALPHABET) - d, d - overlap, rng)
        rot = rng.randrange(len(ALPHABET))
        labels = cycle[rot:] + cycle[:rot]
        support = []
        for run, empty in zip(runs, gaps):
            support.extend(labels[:run])
            labels = labels[run + empty:]
        supports = [support, [perm[x] for x in support]]
        supports.append([perm[x] for x in supports[1]])
        assert len(set(supports[0]) & set(supports[1])) == overlap

        def stationary():
            chart = rng.sample(supports[0], d)
            second = [perm[x] for x in chart]
            return chart_tiles(template, (chart, second, [perm[x] for x in second]))

        def different():
            return chart_tiles(template, [rng.sample(pool, d) for pool in supports])

        if gap:
            a, b = stationary(), different()
            spacers = tuple(
                legal_draw(
                    lambda: no_double_carrier(gap, rng),
                    lambda s: s[0] not in (a[k][-1], b[k][-1]) and s[-1] not in (a[k+1][0], b[k+1][0]),
                )
                for k in range(2)
            )
        else:
            a = legal_draw(stationary, lambda ticks: no_doubles(overlay(ticks, ((), ()))))
            b = legal_draw(different, lambda ticks: no_doubles(overlay(ticks, ((), ()))))
            spacers = ((), ())
        end = start + length
        left = no_double_carrier(start, rng, (a[0][0], b[0][0]))[::-1]
        right = no_double_carrier(LENGTHS[p] - end, rng, (a[-1][-1], b[-1][-1]))
        positive[p] = left + overlay(a, spacers) + right
        adverse[p] = left + overlay(b, spacers) + right
        assert no_doubles(positive[p]) and no_doubles(adverse[p])
        targets.append((p, start, width, gap, overlap))
    return positive, adverse, targets


def calibration():
    summary = {}
    for number, arm in enumerate(MENU):
        cases_scored = []
        for i in range(24):
            positive, adverse, targets = cases(i, number)
            yes, yes_rows = scan(positive, detail=True)
            no, no_rows = scan(adverse, detail=True)
            assert (yes, yes_rows) == scan(positive, detail=True, audit=True)
            assert (no, no_rows) == scan(adverse, detail=True, audit=True)
            nominated = []
            for p, start, width, gap, overlap in targets:
                panel = PANELS[p]
                rows = [
                    next(row for row in registry[arm][panel]["eligible"] if row[:3] == (start, width, gap))
                    for registry in (yes_rows, no_rows)
                ]
                assert all(len(row[-1]["held"]) == overlap for row in rows)
                nominated.append({
                    "panel": panel, "start": start, "width": width, "gap": gap, "held": overlap,
                    "positive_pass": rows[0][3], "adverse_pass": rows[1][3],
                })
            cases_scored.append({
                "index": i, "targets": nominated, "positive": yes, "adverse": no,
                "true_call": all(row["positive_pass"] for row in nominated),
                "false_call": any(row["panel_calls"] >= 2 for row in no.values()),
            })
        summary[arm] = {
            "true_calls": sum(row["true_call"] for row in cases_scored),
            "false_calls": sum(row["false_call"] for row in cases_scored),
            "packets": cases_scored,
        }
    return summary


def main():
    before = perf_counter()
    controls = calibration()
    control_seconds = perf_counter() - before
    eye = read_eyes()
    paired, _ = physical_input()
    observed, detail = scan(eye, detail=True)
    assert (observed, detail) == scan(paired, detail=True, audit=True)
    null_scores = []
    for packet in shuffles(eye, seed=36552000):
        scored, _ = scan(packet)
        independently_scored, _ = scan(packet, audit=True)
        assert scored == independently_scored
        null_scores.append(scored)
    maxima = [max(row["components"] for row in sample.values()) for sample in null_scores]
    tails = {
        arm: (1 + sum(score >= row["components"] for score in maxima)) / (NULL_COUNT + 1)
        for arm, row in observed.items()
    }
    result = {
        "controls": controls, "eye": observed, "eye_detail": detail,
        "null_draws": len(null_scores), "null_maxima": dict(Counter(maxima)), "inclusive_tails": tails,
        "null_summary": {
            arm: {field: dict(Counter(sample[arm].get(field, 0) for sample in null_scores))
                  for field in ("common_shape", "shape_guard", "eligible", "pass", "components")}
            for arm in MENU
        },
        "control_seconds": control_seconds, "seconds": perf_counter() - before,
    }
    dump("separators.json", result)
    print(observed, tails)


if __name__ == "__main__":
    main()
