"""Verify the repeated-output prerequisite independently of the wall text's types."""

import argparse
import itertools
import json
import random
from collections import Counter
from time import perf_counter

from controls import PALETTE, fill_matched_background
from crib import LETTERS
from layout import ROOT, chartless_row_render, physical_visits, read_eyes, short_name
from separate import RAILS, is_legal, rail_indices

SEED = 20261203434
WIDTHS = tuple(map(len, LETTERS))
OUT = ROOT / "results/work/W430"


def exact_by_index(a, b):
    """Find a longest equal tuple using indexed substrings and monotone widths."""
    low, high = 0, min(len(a), len(b)) + 1
    pair = (0, 0)
    while high - low > 1:
        width = (low + high) // 2
        left = {a[i:i + width]: i for i in range(len(a) - width + 1)}
        first = next(((left[b[j:j + width]], j) for j in range(len(b) - width + 1)
                      if b[j:j + width] in left), None)
        if first is None:
            high = width
        else:
            low, pair = width, first
    assert a[pair[0]:pair[0] + low] == b[pair[1]:pair[1] + low]
    return low, pair


def diagonal_counts(a, b):
    hist = {width: Counter() for width in WIDTHS}
    longest = 0
    for offset in range(1 - len(a), len(b)):
        i, j = max(-offset, 0), max(offset, 0)
        extent = min(len(a) - i, len(b) - j)
        running = [0]
        run = 0
        for k in range(extent):
            differs = a[i + k] != b[j + k]
            running.append(running[-1] + differs)
            run = 0 if differs else run + 1
            longest = max(longest, run)
        for width in WIDTHS:
            hist[width].update(running[k + width] - running[k] for k in range(extent - width + 1))
    return longest, hist


def direct_counts(a, b):
    hist = {}
    for width in WIDTHS:
        left = [a[i:i + width] for i in range(len(a) - width + 1)]
        right = [b[i:i + width] for i in range(len(b) - width + 1)]
        hist[width] = Counter(sum(p != q for p, q in zip(x, y)) for x, y in itertools.product(left, right))
    return hist


def rail_audit(a, b):
    ax, ag = zip(*a)
    bx, bg = zip(*b)
    longest, distances = diagonal_counts(ag, bg)
    check, witness = exact_by_index(ag, bg)
    assert check == longest
    assert distances == direct_counts(ag, bg)
    return {
        "max_exact_width": longest,
        "witness_raw": (ax[witness[0]], bx[witness[1]]) if longest else None,
        "counts": {width: dict(sorted(bins.items())) for width, bins in distances.items()},
    }


def packet_audit(panels, body_floor):
    names = list(panels)
    tracks = {
        (name, rail): tuple((visit.raw, visit.glyph) for visit in panels[name]
                           if visit.raw > 1 and visit.body >= body_floor and visit.rail == rail)
        for name, rail in itertools.product(names, RAILS)
    }
    rows = {}
    for a, b in itertools.combinations(names, 2):
        rails = {rail: rail_audit(tracks[a, rail], tracks[b, rail]) for rail in RAILS}
        both = {}
        for assignment in (RAILS, RAILS[::-1]):
            key = "A-up" if assignment[0] == "up" else "B-up"
            assigned = [rails[rail]["counts"][width] for rail, width in zip(assignment, WIDTHS)]
            both[key] = {"min_total_hamming": sum(map(min, assigned)),
                         "two_rail_zero": all(0 in bins for bins in assigned)}
        rows[f"{short_name(a)}-{short_name(b)}"] = {"rails": rails, "assignments": both}
    return rows


def controls(rng):
    widths = (26, 26, 26, 26, 26, 5)
    length = sum(widths)
    blank = physical_visits(chartless_row_render(widths, [0] * length))
    axes = rail_indices({"east1": blank, "west1": blank})
    receipt = []
    for n in range(24):
        seed = rng.getrandbits(64)
        child = random.Random(seed)
        assignment = RAILS if n % 2 == 0 else RAILS[::-1]
        key = "A-up" if assignment[0] == "up" else "B-up"
        cut = [tuple(child.sample(range(3, 17), 2)) for _ in axes]
        while cut[0] == cut[1]:
            cut[1] = tuple(child.sample(range(3, 17), 2))
        shared = child.sample(PALETTE, sum(WIDTHS))
        coords = {}
        patterns = {}
        erased = [set(), set()]
        if n >= 12:
            first = child.sample(range(WIDTHS[0]), 4)
            second = child.sample(range(WIDTHS[1]), 4)
            for i, omit in enumerate(erased):
                omit.update(first[2 * i:2 * i + 2])
                omit.update(WIDTHS[0] + j for j in second[2 * i:2 * i + 2])
        for i, (name, tracks) in enumerate(axes.items()):
            p = tuple(itertools.chain.from_iterable(
                tracks[rail][start:start + width] for rail, start, width in zip(assignment, cut[i], WIDTHS)
            ))
            coords[name] = p
            values = [None] * length
            values[1] = 66
            for clock, (raw, glyph) in enumerate(zip(p, shared)):
                if clock not in erased[i]:
                    values[raw] = glyph
            for clock in sorted(erased[i]):
                raw = p[clock]
                palette = [glyph for glyph in PALETTE if glyph not in shared and glyph not in (values[raw - 1], values[raw + 1])]
                values[raw] = child.choice(palette)
            fill_matched_background((values,), child)
            patterns[name] = values
        panels = {name: physical_visits(chartless_row_render(widths, values)) for name, values in patterns.items()}
        realized = [tuple(panels[name][i].glyph for i in indices) for name, indices in coords.items()]
        actual = sum(a != b for a, b in zip(*realized))
        expected = 0 if n < 12 else 8
        assert actual == expected
        positive = next(iter(packet_audit(panels, 0).values()))["assignments"][key]
        assert positive["min_total_hamming"] <= expected
        assert not expected or actual == 8
        assert expected > 0 or positive["two_rail_zero"]
        shuffled = child.sample(PALETTE, len(PALETTE))
        negative = {}
        for i, name in enumerate(axes):
            exclusive = shuffled[i * 41:(i + 1) * 41]
            path = [child.choice(exclusive), 66]
            for _ in range(length - 2):
                path.append(child.choice([glyph for glyph in exclusive if glyph != path[-1]]))
            assert is_legal(path)
            negative[name] = physical_visits(chartless_row_render(widths, path))
        wrong = next(iter(packet_audit(negative, 0).values()))["assignments"]
        assert all(miss["min_total_hamming"] == sum(WIDTHS) for miss in wrong.values())
        receipt.append({"seed": seed, "assignment": key, "cuts": cut, "planted_hamming": actual,
                        "minimum_hamming": positive["min_total_hamming"], "wrong": wrong})
    return receipt


def summarize(rows):
    by_rail = list(rail for row in rows.values() for rail in row["rails"].values())
    assignments = [one for row in rows.values() for one in row["assignments"].values()]
    width_summaries = {
        width: {
            "compared": sum(sum(rail["counts"][width].values()) for rail in by_rail),
            "exact": sum(rail["counts"][width].get(0, 0) for rail in by_rail),
            "minimum_hamming": min(min(rail["counts"][width]) for rail in by_rail),
        }
        for width in WIDTHS
    }
    return {
        "widest_equal": max(rail["max_exact_width"] for rail in by_rail),
        "min_two_rail_hamming": min(one["min_total_hamming"] for one in assignments),
        "two_rail_with_eight_differences": sum(one["min_total_hamming"] <= 8 for one in assignments),
        "width_stats": width_summaries,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="start timestamp reported by date -u")
    args = parser.parse_args()
    start = perf_counter()
    checked = controls(random.Random(SEED))
    eyes = read_eyes()
    menus = {floor: packet_audit(eyes, floor) for floor in (0, 24)}
    summaries = {floor: summarize(rows) for floor, rows in menus.items()}
    receipt = {
        "utc_start": args.utc, "seed": SEED, "controls": checked, "results": summaries, "per_pair": menus,
        "seconds": perf_counter() - start,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "copy_bound.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"summaries": summaries, "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
