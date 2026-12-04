"""Geometry-matched references for the six-clock broad-palette deficit."""

import bisect
from hashlib import sha256
import itertools
import json
import random
import statistics
import time

from model import LENGTHS, MENU, MODULUS, OUT, load_atlas
from palette_bound import PALETTES, phase_masks
from run import EulerSampler, adjacency, canonical_eyes, encode_text, exact_order, no_doubles, text_of, verified_books
from source_capacity import good_spans

DRAWS = 399
ARMS = {"opening": 20261204024651, "atlas": 20261204024652, "phase": 20261204024653}
PLANT_SEED = 20261204024654
PLANT_DRAWS = 99
PALETTE = PALETTES["FI_punctuation_digits"]
CLOCKS = [clock for clock, rotation, *_ in MENU if rotation == 0]
ORDERS = {clock: exact_order(clock.count) for clock in CLOCKS}
PYTHON_POPCOUNT = getattr(int, "bit_count", None)


def popcount(value):
    return PYTHON_POPCOUNT(value) if PYTHON_POPCOUNT else bin(value).count("1")


def build_masks():
    return {
        clock: tuple(
            sum(1 << t for t in mask)
            for mask in phase_masks(MODULUS, clock.count, clock.sign, ORDERS[clock], PALETTE)
        )
        for clock in CLOCKS
    }


MASKS = build_masks()


def packed_histograms(rows, phases, order):
    counts = [[0] * order for _ in range(MODULUS)]
    for row in rows:
        for t, glyph in enumerate(row):
            counts[glyph][phases[t % 82] % order] += 1
    packed = []
    for row in counts:
        if not any(row):
            continue
        levels = [0] * max(row)
        for t, count in enumerate(row):
            for level in range(count):
                levels[level] |= 1 << t
        packed.append((sum(row), levels))
    return packed


def packed_bound(histogram, masks):
    deficits = []
    for total, levels in histogram:
        if len(levels) == 1:
            (level,) = levels
            best = max(popcount(mask & level) for mask in masks)
        else:
            best = max(sum(popcount(mask & level) for level in levels) for mask in masks)
        deficits.append(total - best)
    return sum(deficits) - max(deficits)


def survey(rows, phases):
    histograms = {order: packed_histograms(rows, phases, order) for order in set(ORDERS.values())}
    return [packed_bound(histograms[ORDERS[clock]], MASKS[clock]) for clock in CLOCKS]


def direct_survey(rows, phases):
    answers = []
    for clock in CLOCKS:
        factors = [pow(clock.count, -clock.sign * phase, MODULUS) for phase in phases]
        groups = {}
        for row in rows:
            for t, glyph in enumerate(row):
                groups.setdefault(glyph, []).append(factors[t % 82])
        deficits = [
            min(sum(residue * factor % MODULUS not in PALETTE for factor in powers)
                for residue in range(1, MODULUS))
            for powers in groups.values()
        ]
        answers.append(sum(deficits) - max(deficits))
    return answers


def permute_phases(rng):
    quotient = list(range(41))
    rng.shuffle(quotient)
    flips = [rng.getrandbits(1) for _ in quotient]
    first = [base + 41 * flip for base, flip in zip(quotient, flips)]
    second = [base + 41 * (1 - flip) for base, flip in zip(quotient, flips)]
    phases = first + second
    assert len(set(phases)) == 82 and [phase % 41 for phase in first] == [phase % 41 for phase in second]
    return phases


def scheduled_spans(eyes, windows, mask_atlas):
    protected = [set(range(24)) for _ in eyes]
    if mask_atlas:
        for _, left, a, right, b, length in windows:
            protected[left].update(range(a, a + length))
            protected[right].update(range(b, b + length))
    samplers = []
    exposures = []
    for row, fixed in zip(eyes, protected):
        spans = []
        start = None
        for t in range(len(row) + 1):
            if t == len(row) or t in fixed:
                if start is not None and t - start >= 2:
                    spans.append((start, t, EulerSampler(row[start:t])))
                start = None
            elif start is None:
                start = t
        samplers.append(spans)
        exposures.append({
            "protected_cells": len(fixed), "eligible_spans": [(a, b) for a, b, _ in spans],
            "interiors": sum(b - a - 2 for a, b, _ in spans),
        })
    return samplers, protected, exposures


def euler_controls(eyes, windows, observed, seed, mask_atlas):
    rng = random.Random(seed)
    samplers, protected, exposures = scheduled_spans(eyes, windows, mask_atlas)
    expected = [adjacency(row) for row in eyes]
    identity = list(range(82))
    rows = []
    mobility = [set() for _ in eyes]
    for draw in range(DRAWS):
        packet = [bytearray(row) for row in eyes]
        for i, spans in enumerate(samplers):
            for a, b, sampler in spans:
                packet[i][a:b] = bytes(sampler.draw(rng))
            assert all(packet[i][t] == eyes[i][t] for t in protected[i])
            assert (packet[i][0], packet[i][-1]) == (eyes[i][0], eyes[i][-1])
            assert adjacency(packet[i]) == expected[i] and no_doubles(packet[i])
        moved = [[t for t, (a, b) in enumerate(zip(old, new)) if a != b] for old, new in zip(eyes, packet)]
        for seen, changes in zip(mobility, moved):
            seen.update(changes)
        result = survey(packet, identity)
        if draw % 40 == 0:
            assert result == direct_survey(packet, identity)
        rows.append({"scores": result, "hamming": sum(map(len, moved)), "sha": sha256(b"".join(packet)).hexdigest()})
    return {
        "inventory": exposures, "ever_moved": list(map(len, mobility)),
        "identity_draws": sum(row["hamming"] == 0 for row in rows),
        "unique_packets": len({row["sha"] for row in rows}),
        "median_hamming": statistics.median(row["hamming"] for row in rows),
        "draws": rows, "tail_count": sum(min(row["scores"]) <= min(observed) for row in rows),
    }


def phase_controls(eyes, observed, seed, draws, replay_some=False):
    rng = random.Random(seed)
    scores = []
    for draw in range(draws):
        phases = permute_phases(rng)
        row = survey(eyes, phases)
        if replay_some and draw % 40 == 0:
            assert row == direct_survey(eyes, phases)
        scores.append(row)
    return {"draws": scores, "tail_count": sum(min(row) <= min(observed) for row in scores)}


def clean_spans(runes, clock):
    step = pow(clock.count, clock.sign, MODULUS)
    for rune, row in runes.items():
        bad = [i for i, (a, b) in enumerate(zip(row, row[1:])) if a == step * b % MODULUS]
        for first, last in good_spans(len(row), bad):
            if last - first >= min(LENGTHS):
                yield rune, first, last


def draw_eligible(rng, spans, used, width):
    starts = []
    for rune, start, end in spans:
        left = start
        for used_start, used_end in used.get(rune, ()):
            if used_end <= left:
                continue
            if used_start >= end:
                break
            if used_start - left >= width:
                starts.append((rune, left, used_start - left - width + 1))
            left = max(left, used_end)
        if end - left >= width:
            starts.append((rune, left, end - left - width + 1))
    totals = list(itertools.accumulate(count for _, _, count in starts))
    draw = rng.randrange(totals[-1])
    i = bisect.bisect_right(totals, draw)
    rune, origin, _ = starts[i]
    start = origin + draw - (totals[i - 1] if i else 0)
    return rune, start, start + width


def phase_power(books):
    rng = random.Random(PLANT_SEED)
    plants = []
    identity = list(range(82))
    for language, runes in books.items():
        for clock in CLOCKS:
            spans = list(clean_spans(runes, clock))
            used = {}
            chart = list(range(MODULUS))
            rng.shuffle(chart)
            bodies = []
            choices = []
            for width in LENGTHS:
                rune, start, end = draw_eligible(rng, spans, used, width)
                choices.append((rune, start, end))
                used.setdefault(rune, []).append((start, end))
                used[rune].sort()
                raw = encode_text(text_of(runes[rune][start:end]), clock)
                bodies.append(bytes(chart[c] for c in raw))
            assert all(map(no_doubles, bodies))
            score = survey(bodies, identity)
            assert score == direct_survey(bodies, identity) and min(score) == 0
            seed = rng.getrandbits(64)
            phases = phase_controls(bodies, score, seed, PLANT_DRAWS)
            plants.append({
                "language": language, "clock": clock.label, "source_spans": choices,
                "phase_seed": seed, "phase_tail_count": phases["tail_count"], "scores": score,
                "cipher_sha": sha256(b"".join(bodies)).hexdigest(),
            })
    return plants


def main():
    start = time.perf_counter()
    books, _ = verified_books()
    plants = phase_power(books)
    eyes, _, _ = canonical_eyes()
    windows = load_atlas()
    identity = list(range(82))
    observed = survey(eyes, identity)
    assert observed == direct_survey(eyes, identity)
    earlier = json.loads((OUT / "palette_bound.json").read_bytes())
    # Keep one observed result across both implementations.
    assert observed == [r["deficit_bound_shared"] for r in earlier["scenes"] if r["palette"] == "FI_punctuation_digits"]
    references = {
        "opening": euler_controls(eyes, windows, observed, ARMS["opening"], False),
        "atlas": euler_controls(eyes, windows, observed, ARMS["atlas"], True),
        "phase": phase_controls(eyes, observed, ARMS["phase"], DRAWS, replay_some=True),
    }
    receipt = {
        "test_seeds": ARMS, "plant_seed": PLANT_SEED, "plants": plants,
        "clock_order": [clock.label for clock in CLOCKS], "eyes": observed,
        "references": references, "runtime_seconds": time.perf_counter() - start,
    }
    destination = OUT / "geometry_nulls.json"
    destination.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"{destination.name}  {receipt['runtime_seconds']:.3f}s")


if __name__ == "__main__":
    main()
