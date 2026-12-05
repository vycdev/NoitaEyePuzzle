"""Natural template opportunity and exact chart-overlap power for W365."""

import random
import sys
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations
from math import comb, sqrt
from runpy import run_path
from time import perf_counter

from screen import ALPHABET, LENGTHS, PANELS, PREFIX, ROOT, WIDTHS, dump, no_double_carrier, no_doubles, scan, sha

SOURCE_DIR = ROOT / "data/reference_texts"
BOOKS = {
    "EN": SOURCE_DIR / "kalevala_english_pg5186.txt",
    "FI": SOURCE_DIR / "kalevala_finnish_pg7000.txt",
}
LAWS = ("permutation", "cycle")
BINS = ((8, 12), (13, 18), (19, 25), (26, 34))
TRIALS = 96


@lru_cache(maxsize=None)
def overlap_distribution(n, distinct, same_ends, law):
    """Distribution of |S ∩ P(S)| conditional on P(first) != last."""
    denominator = comb(n, distinct)
    if law == "permutation":
        weights = {
            h: Fraction(comb(distinct, h) * comb(n - distinct, distinct - h), denominator)
            * (1 - Fraction(h, distinct * distinct))
            for h in range(distinct + 1)
        }
        assert sum(weights.values()) == 1 - Fraction(1, n)
    else:
        weights = {}
        for runs in range(1, min(distinct, n - distinct) + 1):
            h = distinct - runs
            marked_placements = Fraction(
                n * comb(distinct - 1, runs - 1) * comb(n - distinct - 1, runs - 1), runs
            )
            pair_can_join = Fraction(h, distinct * (distinct - 1)) if not same_ends else 0
            weights[h] = Fraction(marked_placements, denominator) * (1 - pair_can_join)
        assert sum(weights.values()) == 1 - (0 if same_ends else Fraction(1, n - 1))
    total = sum(weights.values())
    return {h: value / total for h, value in weights.items() if value}


def orbit_size(perm):
    point = perm[0]
    count = 1
    while point:
        count += 1
        point = perm[point]
    return count


def tiny_exhaustive():
    systems = 0
    legal_charts = 0
    for n in range(4, 8):
        pool = tuple(permutations(range(n)))
        for law in LAWS:
            candidates = pool if law == "permutation" else tuple(p for p in pool if orbit_size(p) == n)
            for d in range(1, n):
                for support in combinations(range(n), d):
                    starts = [support[0]]
                    if d > 1:
                        starts.append(support[-1])
                    domain = set(support)
                    for endpoint in starts:
                        counts = Counter(
                            len(domain & {p[x] for x in support})
                            for p in candidates if p[support[0]] != endpoint
                        )
                        measured = {h: Fraction(v, sum(counts.values())) for h, v in counts.items()}
                        assert measured == overlap_distribution(n, d, endpoint == support[0], law)
                        systems += 1
                        legal_charts += sum(counts.values())
    return {"support_endpoint_systems": systems, "legal_chart_comparisons": legal_charts}


def source_books():
    source_dir = ROOT / "scripts/work/W137"
    sys.path.insert(0, str(source_dir))
    try:
        index_book = run_path(str(source_dir / "replay.py"))["book_index"]
    finally:
        sys.path.pop(0)
    book = {}
    for language in BOOKS:
        runes = index_book(language)
        book[language] = tuple(runes[i] for i in range(26, 51))
    return book


def sliding_census(runes, width):
    starts = 0
    shapes = Counter()
    for rune in runes:
        counts = Counter(rune[:width])
        doubles = sum(a == b for a, b in zip(rune[:width], rune[1:width]))
        size = len(rune)
        starts += size - width + 1
        for start in range(size - width + 1):
            if not doubles:
                shapes[len(counts), rune[start] == rune[start + width - 1]] += 1
            if start + width < size:
                removed, added = rune[start], rune[start + width]
                counts[removed] -= 1
                if counts[removed] == 0:
                    del counts[removed]
                counts[added] += 1
                doubles += (rune[start + width - 1] == added) - (removed == rune[start + 1])
    return starts, shapes


def independent_census(runes, width):
    starts = 0
    composition = Counter()
    for rune in runes:
        bad_joins = tuple(i for i in range(1, len(rune)) if rune[i] == rune[i - 1])
        starts += len(rune) - width + 1
        next_join = iter(bad_joins)
        barrier = next(next_join, len(rune))
        for start in range(len(rune) - width + 1):
            while barrier <= start:
                barrier = next(next_join, len(rune))
            if barrier >= start + width:
                window = rune[start:start + width]
                composition[len(set(window)), window[0] == window[-1]] += 1
    return starts, composition


def candidate_rate(width, distinct, same, law):
    if width - distinct < 3:
        return Fraction(0)
    dist = overlap_distribution(83, distinct, same, law)
    return sum((p for h, p in dist.items() if h >= 3), Fraction(0))


def population(books):
    record = {}
    for language, runes in books.items():
        widths = {}
        for width in WIDTHS:
            starts, shapes = sliding_census(runes, width)
            assert (starts, shapes) == independent_census(runes, width)
            legal = sum(shapes.values())
            repeat = sum(count for (d, _), count in shapes.items() if width - d >= 3)
            stats = {
                "starts": starts, "no_double": legal, "repeat_guard": repeat,
                "shape_counts": [[d, same, n] for (d, same), n in sorted(shapes.items())],
                "emittable_rate": legal / starts, "repeat_given_emittable": repeat / legal,
            }
            for law in LAWS:
                expected_call = sum(n * candidate_rate(width, d, same, law) for (d, same), n in shapes.items())
                stats[law] = {
                    "conditional": float(expected_call / legal),
                    "unconditional": float(expected_call / starts),
                    "held_given_repeat": float(expected_call / repeat) if repeat else 0,
                }
            widths[width] = stats
        record[language] = widths
    return record


def draw_coord(runes, width, rng, earlier=None):
    running = [0]
    for rune in runes:
        running.append(running[-1] + len(rune) - width + 1)
    for _ in range(10000):
        absolute = rng.randrange(running[-1])
        r = bisect_right(running, absolute) - 1
        start = absolute - running[r]
        end = start + width
        if earlier is not None:
            prior, lo, hi = earlier
            if r == prior and lo < end and start < hi:
                continue
        text = runes[r][start:end]
        if no_doubles(text):
            return (r, start, end), text
    raise RuntimeError("natural-text draw cap")


def chart_advance(rng, law):
    order = rng.sample(ALPHABET, len(ALPHABET))
    if law == "permutation":
        return tuple(order)
    mapping = [None] * len(ALPHABET)
    for a, b in zip(order, order[1:] + order[:1]):
        mapping[a] = b
    return tuple(mapping)


def plant_pair(templates, rng, law):
    for _ in range(10000):
        perm = chart_advance(rng, law)
        copies = []
        for template in templates:
            letters = sorted(set(template))
            chart = dict(zip(letters, rng.sample(ALPHABET, len(letters))))
            a = tuple(chart[x] for x in template)
            b = tuple(perm[x] for x in a)
            c = tuple(perm[x] for x in b)
            assert (a[-1] != b[0]) == (b[-1] != c[0])
            if a[-1] == b[0]:
                break
            copies.append((a, b, c))
        if len(copies) == 2:
            return copies
    raise RuntimeError("shared-chart seam cap")


def wilson(successes, trials):
    rate = successes / trials
    z = 1.959963984540054
    adjust = 1 + z * z / trials
    center = (rate + z * z / (2 * trials)) / adjust
    radius = z * sqrt(rate * (1 - rate) / trials + z * z / (4 * trials * trials)) / adjust
    return [max(0.0, center - radius), min(1.0, center + radius)]


def draw_geometry(rng, index, width_bin):
    for _ in range(10_000):
        widths = [rng.randint(*BINS[width_bin]) for _ in range(2)]
        choices = [
            [
                (index + 4 * j + offset) % 9 for offset in range(9)
                if LENGTHS[(index + 4 * j + offset) % 9] >= PREFIX + 3 * width
            ]
            for j, width in enumerate(widths)
        ]
        for a in choices[0]:
            for b in choices[1]:
                if a != b:
                    return widths, (a, b)
    raise RuntimeError("two-panel width registration cap")


def simulate_cell(runes, language, law, width_bin):
    counts = Counter()
    theory_sum = 0.0
    theory_independent_pair_sum = 0.0
    for i in range(TRIALS):
        rng = random.Random(36571000 + 100000 * language + 10000 * law + 1000 * width_bin + i)
        widths, registered_panels = draw_geometry(rng, i, width_bin)
        first, a = draw_coord(runes, widths[0], rng)
        _, b = draw_coord(runes, widths[1], rng, first)
        copies = plant_pair((a, b), rng, LAWS[law])
        figures = []
        templates = (a, b)
        targets = set()
        bodies = [no_double_carrier(length, rng) for length in LENGTHS]
        for p, width, (A, B, C) in zip(registered_panels, widths, copies):
            start = rng.randrange(PREFIX, LENGTHS[p] - 3 * width + 1)
            end = start + 3 * width
            bodies[p] = (
                no_double_carrier(start, rng, (A[0],))[::-1] + A + B + C
                + no_double_carrier(LENGTHS[p] - end, rng, (C[-1],))
            )
            taxa = len(set(A))
            ties = width - taxa
            held = len(set(A) & set(B))
            qualifies = ties >= 3 and held >= 3
            counts["sites"] += 1
            counts["site_repeat_failure"] += ties < 3
            counts["site_held_failure_given_repeat"] += ties >= 3 and held < 3
            counts["site_pass"] += qualifies
            targets.add((PANELS[p], start, width))
            figures.append(qualifies)
        probabilities = [
            float(candidate_rate(len(text), len(set(text)), text[0] == text[-1], LAWS[law]))
            for text in templates
        ]
        theory_sum += sum(probabilities)
        theory_independent_pair_sum += probabilities[0] * probabilities[1]
        scores = scan(bodies, detail=True)
        passed = {
            (panel, hit["start"], hit["width"])
            for panel, row in scores["panels"].items() for hit in row["eligible"] if hit["pass"]
        }
        assert len(passed & targets) == sum(figures)
        counts["two_registered_pass"] += all(figures)
        counts["two_panel_calls"] += scores["totals"]["panel_calls"] >= 2
        counts["incidental_windows"] += len(passed - targets)
    return {
        "packets": TRIALS, "measured": dict(counts),
        "two_site_wilson_95": wilson(counts["two_registered_pass"], TRIALS),
        "analytic_site_rate": theory_sum / (2 * TRIALS),
        "independent_pair_benchmark": theory_independent_pair_sum / TRIALS,
    }


def main():
    before = perf_counter()
    tiny = tiny_exhaustive()
    books = source_books()
    census = population(books)
    census_seconds = perf_counter() - before
    sampled = {}
    for book_idx, (language, runes) in enumerate(books.items()):
        sampled[language] = {}
        for law, name in enumerate(LAWS):
            sampled[language][name] = {
                f"{lo}-{hi}": simulate_cell(runes, book_idx, law, width_bin)
                for width_bin, (lo, hi) in enumerate(BINS)
            }
    result = {
        "tiny": tiny, "sources": {str(path.relative_to(ROOT)): sha(path) for path in BOOKS.values()},
        "runic_lengths": {lang: list(map(len, runes)) for lang, runes in books.items()},
        "census": census, "simulation": sampled, "census_seconds": census_seconds,
        "seconds": perf_counter() - before,
    }
    dump("power.json", result)
    print(tiny, census_seconds, result["seconds"])


if __name__ == "__main__":
    main()
