"""Bound the support of a named plaintext without fitting a naming or a driver."""

import random
import time
from collections import Counter
from itertools import permutations

import replay
from passages import PASSAGES
from trial import (ALPHABET, NAMES, NULL_SEED, PALETTE, RESULTS, ROTATIONS,
                   no_doubles, protocol_digest, read_eye, write_json)

SIZE = len(ALPHABET)
ORDERS = tuple(permutations(range(4)))
RANKS = tuple(range(SIZE))
PALETTES = (30, 40)
SIGN_COUNT = 16


def inverse_tables(order, signs):
    maps = []
    for clock in RANKS:
        labels = RANKS
        for ring in reversed(order):
            step = clock if signs & (1 << ring) else -clock
            inverse = ROTATIONS[ring][step % SIZE]
            labels = tuple(inverse[label] for label in labels)
        maps.append(labels)
    return maps


def cycle_powers():
    """Build the independent clockwise and counterclockwise maps by iteration."""
    powers = {}
    for ring_id, ring in enumerate(replay.RINGS):
        rank_by_label = {label: rank for rank, label in enumerate(replay.LABELS)}
        successor = dict(zip(ring, ring[1:] + ring[:1]))
        for counterclockwise in (False, True):
            step = {b: a for a, b in successor.items()} if counterclockwise else successor
            active = replay.LABELS
            maps = []
            for _ in RANKS:
                maps.append(tuple(rank_by_label[label] for label in active))
                active = "".join(step[label] for label in active)
            assert active == replay.LABELS
            powers[ring_id, counterclockwise] = maps
    return powers


FORWARD_POWERS = cycle_powers()


def forward_tables(order, mask):
    maps = []
    for clock in RANKS:
        images = RANKS
        for ring_id in order:
            is_counterclockwise = bool(mask & (1 << ring_id))
            rotation = FORWARD_POWERS[ring_id, is_counterclockwise][clock]
            images = tuple(rotation[rank] for rank in images)
        maps.append(images)
    return maps


def preimages(images):
    inverse = [0] * SIZE
    assert len(set(images)) == SIZE
    for rank, image in enumerate(images):
        inverse[image] = rank
    return tuple(inverse)


def primary_histogram(body, inverse, phase):
    counts = [0] * SIZE
    # Keep the second copy of clock rows for positions beyond the first cycle.
    for glyph_rank, at_clock in zip(body, inverse[phase:]):
        counts[at_clock[glyph_rank]] += 1
    return counts


def independent_histogram(pairs, forward_preimages, phase):
    counts = Counter(forward_preimages[(clock + phase) % SIZE][rank]
                     for clock, rank in pairs)
    return [counts[rank] for rank in RANKS]


def palette_profile(counts):
    ordered = sorted(counts, reverse=True)
    return (SIZE - ordered.count(0), *(sum(ordered[k:]) for k in PALETTES))


def supplied_controls():
    rng = random.Random(NULL_SEED + 1)
    chart = tuple(g for g in range(125) if g % 3 != 1)[:SIZE]
    decoded_chart = {glyph: rank for rank, glyph in enumerate(chart)}
    checked = []
    for language, passages in enumerate(PASSAGES):
        for mask in range(SIGN_COUNT):
            for attempt in range(1, 10001):
                passage = passages[(mask + attempt - 1) % len(passages)]
                plain = "".join(c for c in passage if c in PALETTE)
                ranks = tuple(ALPHABET.index(c) for c in plain)
                order = rng.choice(ORDERS)
                phase = rng.randrange(SIZE)
                images = ranks
                for ring in order:
                    powers = FORWARD_POWERS[ring, bool(mask & (1 << ring))]
                    images = tuple(powers[(t + phase) % SIZE][rank] for t, rank in enumerate(images))
                ciphertext = tuple(chart[rank] for rank in images)
                if no_doubles(ciphertext):
                    break
            else:
                raise RuntimeError(f"no-double language plant capped for {language=}, {mask=}")
            forward = forward_tables(order, mask)
            inverse = inverse_tables(order, mask) * 3
            independent = tuple(preimages(row) for row in forward)
            numeric = tuple(decoded_chart[glyph] for glyph in ciphertext)
            recovered = tuple(row[rank] for row, rank in zip(inverse[phase:], numeric))
            assert recovered == ranks
            counts = primary_histogram(numeric, inverse, phase)
            assert counts == independent_histogram(tuple(enumerate(numeric)), independent, phase)
            assert palette_profile(counts) == (len(set(ranks)), 0, 0)
            checked.append({"language": ("EN", "FI")[language], "mask": mask,
                            "attempts": attempt, "length": len(plain),
                            "support": len(set(ranks))})

    boundary = {}
    for support in (29, 30, 31, 40, 41, 83):
        ranks = tuple(rng.sample(RANKS, support)) * 2
        order, mask, phase = rng.choice(ORDERS), rng.randrange(SIGN_COUNT), rng.randrange(SIZE)
        forward = forward_tables(order, mask)
        cipher = tuple(forward[(position + phase) % SIZE][rank]
                       for position, rank in enumerate(ranks))
        counts = primary_histogram(cipher, inverse_tables(order, mask) * 3, phase)
        independent = independent_histogram(
            tuple(enumerate(cipher)), tuple(preimages(row) for row in forward), phase
        )
        assert counts == independent
        result = palette_profile(counts)
        assert result == (support, *(2 * max(0, support - k) for k in PALETTES))
        boundary[support] = result
    return {"no_double_positives": checked, "boundary_profiles": boundary}


def scan(source, physical):
    chart = sorted({glyph for row in source for glyph in row[1:]})
    assert len(chart) == SIZE
    numeric = tuple(tuple(chart.index(glyph) for glyph in row[1:]) for row in source)
    independent_observations = []
    for panel in physical:
        # Re-read physical trigrams and rank them using only the number of smaller labels.
        pairs = tuple((t % SIZE, sum(label < glyph for label in chart))
                      for t, glyph in enumerate(panel.glyphs[1:]))
        independent_observations.append(pairs)
    profiles = [{name: Counter() for name in ("support", "outside_30", "outside_40")}
                for _ in source]
    checked = 0
    glyphs = 0
    for order in ORDERS:
        for mask in range(SIGN_COUNT):
            inverse = inverse_tables(order, mask)
            independent = tuple(preimages(row) for row in forward_tables(order, mask))
            assert inverse == list(independent)
            cycling = inverse * 3
            for body, observations, record in zip(numeric, independent_observations, profiles):
                for phase in RANKS:
                    found = primary_histogram(body, cycling, phase)
                    replayed = independent_histogram(observations, independent, phase)
                    assert found == replayed, (order, mask, phase)
                    assert sum(found) == len(body)
                    for column, value in zip(record.values(), palette_profile(found)):
                        column[value] += 1
                    checked += 1
                    glyphs += len(body)
    menu_size = len(ORDERS) * SIGN_COUNT * SIZE
    assert checked == len(source) * menu_size
    by_body = {}
    for name, profile in zip(NAMES, profiles):
        assert all(sum(counts.values()) == menu_size for counts in profile.values())
        by_body[name] = {
            "minimum": {metric: min(counts) for metric, counts in profile.items()},
            "zero_outside_counts": [profile[f"outside_{k}"][0] for k in PALETTES],
            "histograms": {metric: dict(sorted(counts.items())) for metric, counts in profile.items()},
        }
    return {"menu_per_body": menu_size, "checked_histograms": checked,
            "body_cell_assignments_replayed": glyphs, "by_body": by_body}


def main():
    begin = time.perf_counter()
    protocol = protocol_digest("## Follow-up 1 as fixed before running")
    controls = supplied_controls()
    source, physical, pins = read_eye()
    result = scan(source, physical)
    write_json(RESULTS / "support.json", {
        "command": "python3 -B scripts/work/W287/support.py",
        "protocol_sha256": protocol, "pins": pins, "controls": controls,
        **result, "seconds": time.perf_counter() - begin,
    })
    for name, data in result["by_body"].items():
        print(name, data["minimum"], data["zero_outside_counts"])


if __name__ == "__main__":
    main()
