"""Rebuild physical spans and replay registered comparisons and nulls directly."""

import json
import sys
from collections import Counter
from itertools import combinations, groupby
from pathlib import Path
from random import Random
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import corpus
from work.W056.replay import EYE_INTERVALS
from work.W086.replay import physical_panels

OUT = ROOT / "results/work/W107"
WIDTHS = (6, 8, 10)


def physical_inputs():
    panels = physical_panels()
    declared = corpus.load()
    bodies = []
    rows = []
    for panel, (name, cells) in enumerate(panels.items()):
        raw = declared[name]
        assert corpus.triangles(raw["rows"]) == raw["trigrams"]
        bodies.append(tuple(cell[-1] for cell in cells)[1:])
        grouped = groupby(enumerate(cells), key=lambda entry: entry[1][0])
        for pair, entries in grouped:
            indices = [index - 1 for index, _ in entries]
            rows.append((panel, pair, indices[0], indices[-1] + 1))
    return tuple(bodies), rows


def admissible_geometry(rows):
    sites = {}
    for panel, pair, start, end in rows:
        for width in WIDTHS:
            allowed = [
                i for i in range(start, end - width + 1)
                if not any(i < high and i + width > low for low, high in EYE_INTERVALS[panel])
            ]
            if start in allowed:
                sites[panel, pair, start, width] = allowed
    return sites


def characterize(unit):
    histogram = {glyph: unit.count(glyph) for glyph in set(unit)}
    if len(unit) - len(histogram) < 2:
        return None
    ties = {(i, j) for i, j in combinations(range(len(unit)), 2) if unit[i] == unit[j]}
    repeat_sizes = Counter(histogram.values())
    return unit, histogram, repeat_sizes, ties


def signature(bodies, site):
    panel, _, start, width = site
    return characterize(bodies[panel][start:start + width])


def comparison(first, second):
    order1, counts1, profile1, ties1 = first
    order2, counts2, profile2, ties2 = second
    return counts1 == counts2 and order1 != order2, profile1 == profile2 and ties1 != ties2


def direct_scan(bodies, sites):
    counts = []
    hits = set()
    signatures = {site: state for site in sites if (state := signature(bodies, site)) is not None}
    for width in WIDTHS:
        eligible = [site for site in signatures if site[-1] == width]
        total = literal = profile = 0
        for left, right in combinations(eligible, 2):
            if left[0] == right[0]:
                continue
            total += 1
            match, shape = comparison(signatures[left], signatures[right])
            if match:
                literal += 1
                hits.add(("literal", left, right))
            if shape:
                profile += 1
                hits.add(("profile", left, right))
        counts.append([len(eligible), total, literal, profile])
    return counts, hits


def displaced_candidates(bodies, geometric_sites):
    rows = {}
    for site, offsets in geometric_sites.items():
        panel, pair, start, width = site
        if signature(bodies, site) is None:
            continue
        retained = [
            new for new in offsets if signature(bodies, (panel, pair, new, width)) is not None
        ]
        assert start in retained
        rows.setdefault((panel, pair), []).append((width, retained))
    return rows


def redraw_body(body, free, rng):
    start_values = [body[i] for i in free]
    for attempt in range(1, 10_001):
        labels = start_values[:]
        rng.shuffle(labels)
        fill = iter(labels)
        candidate = tuple(next(fill) if i in free else value for i, value in enumerate(body))
        if all(a != b for a, b in zip(candidate, candidate[1:])):
            assert Counter(candidate) == Counter(body)
            assert all(candidate[i] == value for i, value in enumerate(body) if i not in free)
            return candidate, attempt
    raise RuntimeError("Independent shuffle reached the frozen cap")


def independently_shuffle(bodies, sites, seed, packets):
    rng = Random(seed)
    free = [
        {i for i in range(len(body)) if all(not (low <= i < high) for low, high in intervals)}
        for body, intervals in zip(bodies, EYE_INTERVALS)
    ]
    # The proposal list follows coordinate order, even when the cells are stored as a set.
    free = [dict.fromkeys(sorted(indices)) for indices in free]
    for expected_counts, expected_attempts in packets:
        shuffled, attempts = zip(*(redraw_body(body, indices, rng)
                                   for body, indices in zip(bodies, free)))
        counts, _ = direct_scan(shuffled, sites)
        assert counts == expected_counts and list(attempts) == expected_attempts
        yield counts


def independently_displace(bodies, rows, seed, packets):
    rng = Random(seed)
    for expected_counts, expected_starts in packets:
        chosen = []
        for (panel, pair), widths in rows.items():
            available = sorted({start for _, options in widths for start in options})
            rng.shuffle(available)
            priority = {start: rank for rank, start in enumerate(available)}
            chosen.extend((panel, pair, min(options, key=priority.get), width)
                          for width, options in widths)
        counts, _ = direct_scan(bodies, chosen)
        assert counts == expected_counts
        assert [site[2] for site in chosen] == expected_starts
        yield counts


def integer_ratio(counts):
    denominator = sum(row[1] for row in counts)
    numerators = [sum(row[col] for row in counts) for col in (2, 3)]
    return max(numerators), max(1, denominator)


def replay_tail(observed, packets):
    top, bottom = integer_ratio(observed)
    tie = exceed = 0
    for packet in packets:
        null_top, null_bottom = integer_ratio(packet)
        difference = null_top * bottom - top * null_bottom
        tie += difference == 0
        exceed += difference > 0
    return {"ties": tie, "exceed": exceed, "p": (tie + exceed + 1) / 400}


def main():
    began = perf_counter()
    primary = json.loads((OUT / "primary.json").read_text(encoding="utf-8"))
    bodies, rows = physical_inputs()
    assert rows == list(map(tuple, primary["rows"]))
    sites = admissible_geometry(rows)
    assert sites == {tuple(site): options for site, options in primary["geometric_sites"]}
    counts, hits = direct_scan(bodies, sites)
    assert counts == primary["counts"]
    assert hits == {(tag, tuple(left), tuple(right)) for tag, left, right in primary["witnesses"]}
    endpoints = displaced_candidates(bodies, sites)
    assert endpoints == {
        tuple(row): [(width, offsets) for width, offsets in menus]
        for row, menus in primary["repeat_endpoints"]
    }

    controls_checked = 0
    for case in primary["controls"]:
        for entry in case["variants"]:
            first, second = map(characterize, entry["orders"])
            assert list(map(int, comparison(first, second))) == entry["counts"][2:]
            controls_checked += 1

    tails = {
        "shuffle": replay_tail(counts, independently_shuffle(
            bodies, sites, primary["seeds"][0], primary["shuffle"]
        )),
        "endpoint": replay_tail(counts, independently_displace(
            bodies, endpoints, primary["seeds"][1], primary["endpoint"]
        )),
    }
    assert tails == primary["tails"]
    receipt = {
        "raw_trigrams": sum(map(len, bodies)) + len(bodies),
        "physical_pupils": (sum(map(len, bodies)) + len(bodies)) * 3,
        "physical_row_pairs": len(rows),
        "fixed_starts": len(sites),
        "mask_free_geometry_offsets": sum(map(len, sites.values())),
        "observed_counts": counts,
        "witnesses_replayed": len(hits),
        "synthetic_comparisons_replayed": controls_checked,
        "null_packets_replayed": 798,
        "tails": tails,
        "elapsed_seconds": perf_counter() - began,
    }
    (OUT / "replay.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
