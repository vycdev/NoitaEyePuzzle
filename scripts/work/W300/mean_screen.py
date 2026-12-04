"""Necessary palette constraints under a common reversible map of block means."""

import random
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product

import trial as literal
from trial import (
    ALPHABET, ALL_A, COUNT, EAST_WEST, PANELS, PALETTE, PITCHES, PREFIX,
    RESULTS, ROTATED, SEED, bareiss, inverse, matrix, multiply,
)

PRIME = 83
FULL_MASK = (1 << PRIME) - 1
PALETTES = (
    frozenset(ALPHABET.index(c) for c in PALETTE),
    frozenset(ALPHABET.index(c) for c in PALETTE.union("0123456789abcdefghijklmno")),
)
STARTS = (
    ("allA", ALL_A),
    ("allB", (1,) * 9),
    ("eastA-westB", EAST_WEST),
    ("eastB-westA", tuple(1 - phase for phase in EAST_WEST)),
    ("rotated", ROTATED),
)
SEED_SUMS = SEED + 65536


def menu():
    for width in range(2, 6):
        orientations = (False,) if width == 2 else (False, True)
        for origin, (schedule, starts), transpose, diagonal in product(
                range(width + 1), STARTS, orientations, (0, 1)):
            yield width, origin, schedule, starts, transpose, diagonal


def complete_blocks(raw, ranks, width, origin):
    """Use complete blocks only. The first raw glyph is outside the body."""
    output = []
    for panel, stream in enumerate(raw):
        body = tuple(ranks[value] for value in stream[1:])
        for index, first in enumerate(range(origin, len(body) - width + 1, width)):
            output.append((panel, index, first, body[first:first + width]))
    return output


def mean(values):
    return sum(values) * pow(len(values), -1, PRIME) % PRIME


@lru_cache(maxsize=None)
def allowances(centered, palette_index):
    """Compute translations by rotating an F83 residue bitset."""
    mask = FULL_MASK
    for value in centered:
        mask &= SHIFT_MASKS[palette_index][value]
    return mask


SHIFT_MASKS = tuple(tuple(sum(1 << ((rank - residue) % PRIME) for rank in palette)
                          for residue in range(PRIME)) for palette in PALETTES)


@lru_cache(maxsize=None)
def centered_plain(cipher, row, transpose, diagonal):
    cipher_mean = mean(cipher)
    centered = tuple((value - cipher_mean) % PRIME for value in cipher)
    operator = inverse(matrix(row, len(cipher), transpose, diagonal))
    assert operator is not None
    plain = multiply(operator, centered)
    assert sum(plain) % PRIME == 0
    return plain


def evaluate(blocks, starts, transpose, diagonal, retain):
    masks = {}
    panel_masks = {}
    singletons = [0, 0]
    panel_singletons = [set(), set()]
    representatives = defaultdict(list) if retain else None
    counts = Counter()
    for panel, index, first, block in blocks:
        phase = starts[panel] ^ (index % 2)
        key = (phase, sum(block) % PRIME)
        counts[key] += 1
        centered = centered_plain(block, PITCHES[phase], transpose, diagonal)
        individual = [allowances(centered, palette) for palette in range(len(PALETTES))]
        if retain:
            representatives[key].append((panel, first, block))
        previous = masks.setdefault(key, [FULL_MASK, FULL_MASK])
        previous_panel = panel_masks.setdefault((panel, key), [FULL_MASK, FULL_MASK])
        for palette, mask in enumerate(individual):
            previous[palette] &= mask
            previous_panel[palette] &= mask
            if not mask:
                singletons[palette] += 1
                panel_singletons[palette].add(panel)

    metrics = []
    for palette in range(len(PALETTES)):
        failed = sorted(key for key, group in masks.items() if not group[palette])
        failed_panels = {panel for (panel, _), group in panel_masks.items() if not group[palette]}
        outcome = {
            "failed_blocks": singletons[palette],
            "failed_groups": len(failed),
            "failed_panels": len(failed_panels),
            "failed_singleton_panels": len(panel_singletons[palette]),
        }
        if retain:
            outcome["equal_sum_witness"] = next(
                (key for key in failed if counts[key] > 1 and
                 all(allowances(centered_plain(block, PITCHES[key[0]], transpose, diagonal), palette)
                     for _, _, block in representatives[key])), None)
            outcome["first_witness"] = failed[0] if failed else None
        metrics.append(outcome)
    return metrics, masks, representatives


@lru_cache(maxsize=None)
def quotient_coordinates(block, phase, transpose, diagonal):
    """Independent Cramer solution for p[j]-p[0] with j from 1 to k-1."""
    width = len(block)
    pitch = literal.replay.SOURCE_PITCHES[phase]
    direction = -1 if transpose else 1

    def entry(i, j):
        return pitch[(direction * (j - i)) % width] + diagonal * (i == j)

    quotient = [[entry(i, j) - entry(0, j) for j in range(1, width)] for i in range(1, width)]
    determinant = bareiss(quotient)
    assert determinant % PRIME
    scale = pow(determinant, -1, PRIME)
    difference = [block[i] - block[0] for i in range(1, width)]
    relative = [0]
    for column in range(width - 1):
        replacement = [row[:column] + [difference[i]] + row[column + 1:]
                       for i, row in enumerate(quotient)]
        relative.append(bareiss(replacement) * scale % PRIME)
    relative_mean = mean(relative)
    return tuple((value - relative_mean) % PRIME for value in relative)


def independent_masks(groups, transpose, diagonal):
    seen_cells = 0
    restored = {}
    for key, entries in groups.items():
        phase, total = key
        offsets = set()
        for _, _, values in entries:
            assert sum(values) % PRIME == total
            offsets.update(quotient_coordinates(values, phase, transpose, diagonal))
            seen_cells += len(values)
        restored[key] = [
            sum(1 << shift for shift in range(PRIME)
                if all((shift + offset) % PRIME in palette for offset in offsets))
            for palette in PALETTES
        ]
    return restored, seen_cells


def make_witness(key, groups, chart, reference):
    entries = []
    for panel, first, ranks in groups[key]:
        physical, cells, _ = reference[panel]
        digits = [tuple(physical[row][column] for row, column in cell["coordinates"])
                  for cell in cells[first + 1:first + 1 + len(ranks)]]
        assert [int("".join(map(str, triple)), base=5) for triple in digits] == [
            chart[value] for value in ranks]
        entries.append([PANELS[panel], first, ranks])
    return {"phase": "AB"[key[0]], "sum": key[1], "blocks": entries}


def blocks_matched_nulls(raw, width, origin, rng):
    cuts = [
        tuple(range(origin + 1, len(stream) - width + 1, width))
        for stream in raw
    ]
    for _ in range(COUNT):
        seed = rng.getrandbits(64)
        packet_rng = random.Random(seed)
        packet = []
        attempts = 0
        for stream, starts in zip(raw, cuts):
            permuted = [first for first in starts if first > PREFIX]
            for attempt in range(1, 10001):
                candidate = list(stream)
                for first in permuted:
                    block = list(stream[first:first + width])
                    packet_rng.shuffle(block)
                    candidate[first:first + width] = block
                if literal.clean_body(candidate[1:]):
                    break
            else:
                raise RuntimeError("block-sum null budget exceeded")
            assert candidate[:PREFIX + 1] == list(stream[:PREFIX + 1])
            assert Counter(candidate) == Counter(stream)
            assert all(sum(candidate[first:first + width]) == sum(stream[first:first + width])
                       for first in starts)
            assert candidate[starts[-1] + width:] == list(stream[starts[-1] + width:])
            packet.append(tuple(candidate))
            attempts += attempt
        yield packet, (seed, attempts)


def planted_blocks(cell):
    width, origin, _, starts, transpose, diagonal = cell
    expected = {}
    test = []
    for panel in range(len(PANELS)):
        source = (literal.EN, literal.FI)[panel % 2][(panel + width) % 3]
        ranks = [ALPHABET.index(char) for char in source]
        for index, first in enumerate(range(origin, len(ranks) - width + 1, width)):
            phase = starts[panel] ^ (index % 2)
            plain = ranks[first:first + width]
            pitch = literal.replay.SOURCE_PITCHES[phase]
            nominal = literal.replay.convolve(plain, pitch, transpose, diagonal)
            source_mean = mean(plain)
            target_mean = (source_mean ** 3 + (17 if phase else 31)) % PRIME
            shift = target_mean - mean(nominal)
            cipher = tuple((value + shift) % PRIME for value in nominal)
            expected[(phase, sum(cipher) % PRIME)] = source_mean
            test.append((panel, index, first, cipher))
    return test, expected


def plant_audit(cells):
    assert [len(palette) for palette in PALETTES] == [41, 66]
    assert len({value ** 3 % PRIME for value in range(PRIME)}) == PRIME
    checks = 0
    for cell in cells:
        _, _, _, starts, transpose, diagonal = cell
        blocks, expected = planted_blocks(cell)
        outcomes, masks, groups = evaluate(blocks, starts, transpose, diagonal, retain=True)
        assert all(outcome["failed_groups"] == 0 for outcome in outcomes)
        assert all(all(mask & (1 << expected[key]) for mask in pair) for key, pair in masks.items())
        independent, seen = independent_masks(groups, transpose, diagonal)
        assert masks == independent
        checks += seen

    # A toy pair with individually compatible centered patterns and no common shift.
    prime = 7
    palette = {0, 1, 3}
    possible = {}
    for a, b in product(range(prime), repeat=2):
        centered = (a, b, (-a - b) % prime)
        allowed = {shift for shift in range(prime) if all((x + shift) % prime in palette for x in centered)}
        if allowed:
            possible[centered] = allowed
    witness = next((a, b) for a, b in product(possible, repeat=2) if not possible[a] & possible[b])
    return checks, [list(block) for block in witness]


def main():
    started = time.monotonic()
    cells = tuple(menu())
    assert len(cells) == 330
    plant_cells, toy_conflict = plant_audit(cells)
    print(f"{len(cells)} bilingual nonlinear-mean plants passed with {plant_cells} independently checked cells.",
          flush=True)

    raw, reference, chart = literal.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    prefix_nulls = list(literal.null_packets(raw))
    rng = random.Random(SEED_SUMS)
    eye_records = []
    null_records = {}
    total_counts = {arm: [[0, 0] for _ in range(COUNT)] for arm in ("prefix24", "block_sum")}
    second_arm = []
    eye_audit_cells = 0
    for width, origin, schedule, starts, transpose, diagonal in cells:
        if (width, origin) not in null_records:
            block_nulls = list(blocks_matched_nulls(raw, width, origin, rng))
            second_arm.append({"width": width, "origin": origin, "draws": [draw for _, draw in block_nulls]})
            all_arms = {"prefix24": prefix_nulls, "block_sum": block_nulls}
            null_records[width, origin] = {
                arm: [complete_blocks(packet, ranks, width, origin) for packet, _ in cohort]
                for arm, cohort in all_arms.items()
            }

        blocks = complete_blocks(raw, ranks, width, origin)
        outcomes, masks, groups = evaluate(blocks, starts, transpose, diagonal, retain=True)
        independent, seen = independent_masks(groups, transpose, diagonal)
        assert independent == masks, (width, origin, schedule, transpose, diagonal)
        eye_audit_cells += seen
        record = {"width": width, "origin": origin, "schedule": schedule,
                  "transpose": transpose, "diagonal": diagonal, "complete_blocks": len(blocks),
                  "groups": len(groups), "palettes": outcomes}
        for outcome in outcomes:
            for field in ("first_witness", "equal_sum_witness"):
                key = outcome[field]
                if key is not None:
                    outcome[field] = make_witness(key, groups, chart, reference)
        record["null_pass_counts"] = {}
        for arm, cohort in null_records[width, origin].items():
            pass_counts = [0, 0]
            for draw, null_blocks in enumerate(cohort):
                metrics, _, _ = evaluate(null_blocks, starts, transpose, diagonal, retain=False)
                for palette, metric in enumerate(metrics):
                    if metric["failed_groups"] == 0:
                        pass_counts[palette] += 1
                        total_counts[arm][draw][palette] += 1
            record["null_pass_counts"][arm] = pass_counts
        eye_records.append(record)

    receipt = {
        "script_seconds": time.monotonic() - started,
        "regenerate": "python3 -B scripts/work/W300/mean_screen.py",
        "plant_cells": plant_cells,
        "toy_pair_centered": toy_conflict,
        "eye_replay_cells": eye_audit_cells,
        "palettes": [sorted(palette) for palette in PALETTES],
        "settings": eye_records,
        "prefix_null_seeds": [record for _, record in prefix_nulls],
        "block_sum_null_seeds_and_attempts": second_arm,
        "total_passing_settings_by_draw": total_counts,
    }
    # Keep witnesses in a dense compact receipt without changing their content.
    target = RESULTS / "means.json"
    import json
    target.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(eye_records)} scopes, {eye_audit_cells} independently replayed Eye glyphs, "
          f"{receipt['script_seconds']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
