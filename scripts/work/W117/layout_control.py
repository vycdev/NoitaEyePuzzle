#!/usr/bin/env python3
"""Replay a word-length-matched layout control and its matched target null."""

from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from itertools import accumulate
import json
import random
from time import perf_counter

from book_masks import all_equal_pairs
from screen import (
    BOOKS, CAPACITY, RESULTS, digest, no_double, read_book, read_eyes, utc, window_populations,
)

DRAWS = 199
TARGET_LAYOUT_DRAWS = 16
WINDOWS = 64
PROPOSALS = 10_000
SOURCE_SEED = 2026120311720
LAYOUT_SEED = 2026120311721
TARGET_SEED = 2026120311722


@dataclass(frozen=True)
class Layout:
    bits: int
    runs: tuple


def build_layout(lengths):
    width = sum(lengths) + len(lengths) - 1
    separators = tuple(total - 1 for total in accumulate(n + 1 for n in lengths[:-1]))
    bits = sum(1 << position for position in separators)
    starts = (0, *(position + 1 for position in separators))
    runs = tuple(zip(starts, (*separators, width)))
    return Layout(bits, runs)


def sample_layouts(bodies, primary):
    source_rng = random.Random(SOURCE_SEED)
    layout_rng = random.Random(LAYOUT_SEED)
    routes = {panel: [] for panel in bodies}
    for edition, path in BOOKS.items():
        assert digest(path) == primary["books"][edition]["sha256"]
        books = read_book(path, edition)
        used = [[] for _ in books]
        for panel, glyphs in bodies.items():
            width = len(glyphs)
            population = window_populations(books, width)
            proposals = 0
            for _ in range(WINDOWS):
                while True:
                    proposals += 1
                    if proposals > PROPOSALS:
                        raise TimeoutError("disjoint window cap")
                    token = source_rng.randrange(population[-1])
                    runo = bisect_right(population, token) - 1
                    start = token - population[runo]
                    stop = start + width
                    if all(stop <= left or start >= right for left, right in used[runo]):
                        used[runo].append((start, stop))
                        break
                window = books[runo][start:stop]
                lengths = tuple(map(len, window.split(" ")))
                original = build_layout(lengths)
                assert original.bits == sum(1 << i for i, char in enumerate(window) if char == " ")
                controls = []
                for _ in range(DRAWS):
                    interior = list(lengths[1:-1])
                    layout_rng.shuffle(interior)
                    controls.append(build_layout((lengths[0], *interior, lengths[-1])))
                location = [edition, runo + 1, start, lengths]
                routes[panel].append((location, original, controls))
    return routes


def target_packet(bodies, rng):
    output = {}
    for panel, glyphs in bodies.items():
        prefix, tail = glyphs[:24], list(glyphs[24:])
        for attempt in range(1, PROPOSALS + 1):
            rng.shuffle(tail)
            proposal = prefix + tuple(tail)
            if no_double(proposal):
                break
        else:
            raise TimeoutError("matched target shuffle cap")
        assert proposal[:24] == glyphs[:24] and Counter(proposal) == Counter(glyphs)
        output[panel] = (proposal, attempt)
    return output


def pair_constraints(glyphs):
    pairs = all_equal_pairs(glyphs)
    odd = [(1 << (r + 1)) - (1 << l) for l, r in pairs if (r - l) % 2]
    entry = [(1 << r, (1 << r) - (1 << l)) for l, r in pairs]
    return odd, entry


def accepts(mask, odd, entry):
    for span in odd:
        if not (mask & span):
            return False
    for separator, leadup in entry:
        if mask & separator and not mask & leadup:
            return False
    return True


def invalid_runs(glyphs, runs):
    bad = set()
    for start, end in runs:
        first = set(glyphs[start:end:2])
        second = set(glyphs[start + 1:end:2])
        if first & second or max(len(first), len(second)) > CAPACITY:
            bad.add((start, end))
        elif end < len(glyphs) and (glyphs[end] in first or glyphs[end] in second):
            bad.add((start, end))
    return bad


def score_panel(glyphs, routes, n_shuffles, replay):
    odd, entry = pair_constraints(glyphs)
    bad = invalid_runs(glyphs, replay)
    passed_real, passed_shuffled = 0, [0] * n_shuffles
    by_edition = Counter()
    for location, natural, controls in routes:
        passed = accepts(natural.bits, odd, entry)
        assert passed == bad.isdisjoint(natural.runs)
        passed_real += passed
        by_edition[location[0]] += passed
        for i, control in enumerate(controls[:n_shuffles]):
            passed = accepts(control.bits, odd, entry)
            assert passed == bad.isdisjoint(control.runs)
            passed_shuffled[i] += passed
    return passed_real, passed_shuffled, dict(by_edition)


def all_runs(routes, n_shuffles):
    return {
        run for _, natural, controls in routes
        for layout in (natural, *controls[:n_shuffles])
        for run in layout.runs
    }


def assert_small_layouts():
    cases = (
        ((0, 3, 5, 0), (0, 4, 10)),
        ((2, 1, 1, 2), (2, 4, 6)),
        ((1, 2, 1), (1, 4)),
    )
    for lengths, positions in cases:
        layout = build_layout(lengths)
        assert layout.bits == sum(1 << i for i in positions)
        assert tuple(right - left for left, right in layout.runs) == lengths


def main():
    start, clock = utc(), perf_counter()
    assert_small_layouts()
    primary = json.loads((RESULTS / "screen.json").read_text(encoding="utf-8"))
    bodies, independent, fingerprints = read_eyes()
    assert bodies == independent and fingerprints == primary["input_sha256"]
    routes = sample_layouts(bodies, primary)
    population = sum(map(len, routes.values()))
    assert population == 2 * WINDOWS * len(bodies)
    eye = {
        panel: score_panel(glyphs, routes[panel], DRAWS, all_runs(routes[panel], DRAWS))
        for panel, glyphs in independent.items()
    }
    natural = sum(row[0] for row in eye.values())
    source_null = [sum(row[1][i] for row in eye.values()) for i in range(DRAWS)]
    target_stat = TARGET_LAYOUT_DRAWS * natural - sum(source_null[:TARGET_LAYOUT_DRAWS])
    tested_runs = {panel: all_runs(route, TARGET_LAYOUT_DRAWS) for panel, route in routes.items()}
    target_rng = random.Random(TARGET_SEED)
    target_null = []
    proposals = []
    for _ in range(DRAWS):
        packet = target_packet(bodies, target_rng)
        by_panel = [
            score_panel(glyphs, routes[panel], TARGET_LAYOUT_DRAWS, tested_runs[panel])
            for panel, (glyphs, _) in packet.items()
        ]
        score = sum(TARGET_LAYOUT_DRAWS * real - sum(layout) for real, layout, _ in by_panel)
        target_null.append(score)
        proposals.append(max(attempt for _, attempt in packet.values()))
    record = {
        "start_utc": start, "end_utc": utc(),
        "wall_seconds": round(perf_counter() - clock, 4), "population": population,
        "source_nat": natural, "source_null": source_null,
        "source_rank_numerator": 1 + sum(score >= natural for score in source_null),
        "target_stat": target_stat, "target_null": target_null,
        "target_rank_numerator": 1 + sum(score >= target_stat for score in target_null),
        "target_max_proposals_by_packet": proposals,
        "windows": {panel: [location for location, _, _ in rows] for panel, rows in routes.items()},
        "natural_passes_by_panel": {panel: row[2] for panel, row in eye.items()},
    }
    path = RESULTS / "layout_control.json"
    path.write_text(json.dumps(record, separators=(",", ":")) + "\n", encoding="utf-8")
    print("Source layout count and inclusive rank:", natural, record["source_rank_numerator"])
    print("Matched target statistic and inclusive rank:", target_stat, record["target_rank_numerator"])
    print("Run seconds:", record["wall_seconds"])


if __name__ == "__main__":
    main()
