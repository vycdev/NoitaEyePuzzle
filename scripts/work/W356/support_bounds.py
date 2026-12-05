"""Certify out-of-palette cells without selecting a key, chart or read order."""

import itertools
import json
import string
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from order_and_nulls import EMIT, PRIMARY, blocks, emit_encode, local_draws, original_draws
import replay
from trial import (
    ALPHABET, GENERATED, HEAD, PLANT_CHART, RANK, RESULTS, read_eyes, synthetic_panel,
    pin, write_json,
)

SIZE = len(ALPHABET)
PUNCTUATION = ".,:;!?'-\"()"
PALETTE_STRINGS = (
    ("letters_space", HEAD),
    ("with_prose_punctuation", HEAD + PUNCTUATION),
    ("also_digits", HEAD + PUNCTUATION + string.digits),
    ("also_w004_lowercase", HEAD + PUNCTUATION + string.digits
     + "".join(letter for letter in ALPHABET if letter in string.ascii_lowercase)),
)
PALETTES = tuple(frozenset(RANK[letter] for letter in letters) for _, letters in PALETTE_STRINGS)
BIT_COUNT = tuple(bin(value).count("1") for value in range(1 << 9))
UNIVERSE = (1 << SIZE) - 1


def hall_deficit(rows):
    unions = [0]
    largest = 0
    for row in rows:
        unions.extend(neighbors | row for neighbors in unions.copy())
    for subset, neighbors in enumerate(unions):
        largest = max(largest, BIT_COUNT[subset] - BIT_COUNT[neighbors])
    return largest


def reachable_deficit(rows):
    possible = {0}
    for row in rows:
        later = possible.copy()
        for used in possible:
            choices = row & ~used
            while choices:
                one_choice = choices & -choices
                later.add(used | one_choice)
                choices ^= one_choice
        possible = later
    return len(rows) - max(BIT_COUNT[mask] for mask in possible)


@lru_cache(maxsize=65536)
def exact_deficit(observed, shifts, palette):
    neighbors = tuple(sum(1 << i for i, shift in enumerate(shifts)
                          if (glyph - shift) % SIZE in palette) for glyph in observed)
    if not any(neighbors):
        assert reachable_deficit(neighbors) == len(observed)
        return len(observed)
    deficit = hall_deficit(neighbors)
    assert deficit == reachable_deficit(neighbors)
    return deficit


def all_binary_controls():
    cases = 0
    for size in range(1, 5):
        orders = list(itertools.permutations(range(size)))
        for rows in itertools.product(range(1 << size), repeat=size):
            brute = max(sum(bool(mask & (1 << slot)) for mask, slot in zip(rows, order))
                        for order in orders)
            assert size - brute == hall_deficit(rows) == reachable_deficit(rows)
            cases += 1
    return cases


def block_inventory(panel, setting):
    key_ranks = tuple(RANK[letter] for letter in setting.add_key)
    for start, end, clock in blocks(panel, setting.reset):
        glyphs = panel.raw[start + 2:end + 2]
        shifts = tuple(key_ranks[(clock + i) % len(key_ranks)] for i in range(len(glyphs)))
        yield glyphs, shifts


def ranked_blocks(panel, widths, setting, chart_rank):
    """Rebuild the same inventories from rendered row widths, without CSV groups."""
    cursor = 2
    raw_end = 0
    segment_ends = []
    for width in widths:
        raw_end += width
        if raw_end > 2:
            segment_ends.append(raw_end)
    if setting.reset == "body":
        segment_ends = [len(panel.raw)]
    for stop in segment_ends:
        t = 0
        for block_start in range(cursor, stop, 9):
            word = panel.raw[block_start:min(block_start + 9, stop)]
            symbols = (setting.add_key[i] for i in
                       ((t + delta) % len(setting.add_key) for delta in range(len(word))))
            yield (tuple(sorted(chart_rank[x] for x in word)),
                   tuple(sorted(replay.LETTER_RANK[a] for a in symbols)))
            t += len(word)
        cursor = stop


def fixed_chart_bounds(panels, chart, setting):
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    by_panel = {}
    for panel in panels:
        ledger = tuple(block_inventory(panel, setting))
        inventories = tuple((tuple(sorted(chart_rank[x] for x in glyphs)), tuple(sorted(shifts)))
                            for glyphs, shifts in ledger)
        assert inventories == tuple(ranked_blocks(panel, panel.raw_widths, setting, chart_rank))
        totals = tuple(sum(exact_deficit(glyphs, shifts, palette) for glyphs, shifts in inventories)
                       for palette in PALETTES)
        by_panel[panel.name] = totals
    return by_panel


@lru_cache(maxsize=None)
def translated_set(palette, shifts):
    ranks = {(rank + shift) % SIZE for rank in palette for shift in shifts}
    return sum(1 << rank for rank in ranks)


@lru_cache(maxsize=65536)
def independently_allowed(palette, occurrence_shifts):
    return tuple(rank for rank in range(SIZE) if all(
        any((rank - shift) % SIZE in palette for shift in shifts) for shifts in occurrence_shifts
    ))


def members(mask):
    return tuple(rank for rank in range(SIZE) if mask & (1 << rank))


def rank_domains(occurrences, palette):
    domains = {}
    for glyph, observation in occurrences.items():
        viable = UNIVERSE
        for shifts in observation:
            viable &= translated_set(palette, shifts)
        domains[glyph] = viable
    return domains


def hall_cut(domains):
    """Inspect an ordered sequence of Hall subsets and keep the largest deficit."""
    ordered = sorted(domains, key=lambda glyph: (len(members(domains[glyph])), glyph))
    best_size, best_mask, deficiency = 0, 0, 0
    neighbors = 0
    for length, glyph in enumerate(ordered, 1):
        neighbors |= domains[glyph]
        deficit = length - len(members(neighbors))
        if deficit > deficiency:
            best_size, best_mask, deficiency = length, neighbors, deficit
    return {"glyphs": ordered[:best_size], "ranks": members(best_mask), "deficit": deficiency}


def check_domain_certificate(occurrences, palette, domains, cut):
    for glyph, observation in occurrences.items():
        direct = independently_allowed(palette, tuple(sorted(observation)))
        assert members(domains[glyph]) == direct
    direct_cut = sorted({
        rank for label in cut["glyphs"]
        for rank in independently_allowed(palette, tuple(sorted(occurrences[label])))
    })
    assert tuple(direct_cut) == cut["ranks"]
    assert len(cut["glyphs"]) - len(direct_cut) == cut["deficit"]


def arbitrary_chart_bounds(panels, setting):
    raw_blocks = [slot for panel in panels for slot in block_inventory(panel, setting)]
    observations = defaultdict(set)
    counts = Counter()
    for glyphs, shifts in raw_blocks:
        shift_set = tuple(sorted(set(shifts)))
        counts.update(glyphs)
        for glyph in set(glyphs):
            observations[glyph].add(shift_set)
    full_shift_set = tuple(sorted({RANK[letter] for letter in setting.add_key}))
    all_phase_observations = {glyph: {full_shift_set} for glyph in observations}
    output = {}
    for (name, _), palette in zip(PALETTE_STRINGS, PALETTES):
        domain = rank_domains(observations, palette)
        cut = hall_cut(domain)
        check_domain_certificate(observations, palette, domain, cut)
        all_phases = rank_domains(all_phase_observations, palette)
        any_phase_cut = hall_cut(all_phases)
        check_domain_certificate(all_phase_observations, palette, all_phases, any_phase_cut)
        common_ranks, = set(all_phases.values())
        common_size = len(members(common_ranks))
        min_outside_count = sum(sorted(counts.values())[:max(0, len(counts) - common_size)])
        output[name] = {
            "fixed_block_hall_cut": cut,
            "fixed_block_empty_labels": sorted(glyph for glyph, ranks in domain.items() if not ranks),
            "fixed_block_domain_union_size": len(set().union(*(set(members(x)) for x in domain.values()))),
            "any_phase_rank_support": common_size,
            "any_phase_hall_cut": any_phase_cut,
            "any_phase_min_outside_cells": min_outside_count,
        }
    return output


def control_packets():
    cases = all_binary_controls()
    positive = 0
    english = "WE CARRIED THE LANTERN INTO THE MILL AND SET IT BY THE DOOR"
    finnish = "KANSAN LAULU KUULUI METSÄN REUNASTA KUN KULJIMME KOTIIN"
    for setting in EMIT:
        scrambled_chart = tuple(reversed(PLANT_CHART))
        for text in (english, finnish):
            widths = (8, 13, len(text) + 2 - 21)
            frame = 124
            raw = emit_encode(text, setting, scrambled_chart, widths, frame)
            panel = synthetic_panel("positive", raw, widths)
            arbitrary = arbitrary_chart_bounds([panel], setting)
            assert fixed_chart_bounds([panel], scrambled_chart, setting)["positive"] == (0, 0, 0, 0)
            for record in arbitrary.values():
                assert record["any_phase_min_outside_cells"] == 0
                assert record["fixed_block_hall_cut"]["deficit"] == 0
            positive += 1

    narrow = PALETTES[0]
    terminal = max(RANK[letter] for letter in PRIMARY[0].add_key)
    assert terminal == 27
    observations = {glyph: {(0,), (terminal,)} for glyph in [1, 2, 3, 4]}
    domains = rank_domains(observations, narrow)
    cut = hall_cut(domains)
    check_domain_certificate(observations, narrow, domains, cut)
    assert cut == {"glyphs": [1, 2, 3, 4], "ranks": (27, 28, 29), "deficit": 1}
    assert exact_deficit((0, 55, 60), (0, 1, 27), narrow) == 1
    assert exact_deficit((1, 55), (0, 27), narrow) == 0
    return {"all_1_to_4_binary_matrices": cases, "bilingual_positive_packets": positive,
            "chart_independent_negative": cut, "fixed_chart_negative_deficit": 1}


def record_packet(panels, chart):
    return {setting.label: {"fixed_chart": fixed_chart_bounds(panels, chart, setting),
                            "arbitrary_chart": arbitrary_chart_bounds(panels, setting)}
            for setting in PRIMARY}


def check_literally_decoded(panels, eye_bounds):
    primary = json.loads((GENERATED / "primary_outputs.json").read_text(encoding="utf-8"))["eye"]
    emitted = json.loads((GENERATED / "order_and_nulls_outputs.json").read_text(encoding="utf-8"))["eye"]
    literal = {}
    for row in primary + emitted:
        label = row["setting"]
        literal[label] = {}
        for panel in panels:
            ranks = [RANK[letter] for letter in row["plaintexts"][panel.name]]
            counts = tuple(sum(rank not in palette for rank in ranks) for palette in PALETTES)
            literal[label][panel.name] = counts
            key = label.rsplit("/", 1)[0] + "/primary"
            if label.endswith(("/primary", "/emit_clock")):
                lower = eye_bounds[key]["fixed_chart"][panel.name]
                assert all(counter >= limit for counter, limit in zip(counts, lower))
    return literal


def compact_null(draw, record):
    return {"draw": draw, "settings": {
        setting: {
            "fixed_chart_packet_deficits": tuple(map(sum, zip(*result["fixed_chart"].values()))),
            "arbitrary_chart_block_hall_deficits": [
                row["fixed_block_hall_cut"]["deficit"] for row in result["arbitrary_chart"].values()],
            "arbitrary_chart_any_phase_min_outside": [
                row["any_phase_min_outside_cells"] for row in result["arbitrary_chart"].values()],
        } for setting, result in record.items()
    }}


def main():
    start = time.perf_counter()
    controls = control_packets()
    panels, chart = read_eyes()
    eye = record_packet(panels, chart)
    literal = check_literally_decoded(panels, eye)
    null_tables = {}
    for name, draws in (("original", original_draws), ("block_preserving", local_draws)):
        table = []
        for draw, _, shuffled, _ in draws(panels):
            if shuffled is None:
                table.append({"draw": draw, "status": "UNKNOWN"})
                continue
            actual = record_packet(shuffled, chart)
            if name == "block_preserving":
                assert actual == eye
            table.append(compact_null(draw, actual))
        null_tables[name] = table
    receipt = {"command": "python3 -B scripts/work/W356/support_bounds.py",
               "source": pin(Path(__file__)), "palettes": dict(PALETTE_STRINGS),
               "controls": controls, "eye": eye, "literal_counts_by_panel": literal,
               "nulls": null_tables, "distinct_checked_fixed_graphs": exact_deficit.cache_info().misses,
               "seconds": time.perf_counter() - start}
    write_json(RESULTS / "support_bounds.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("controls", "distinct_checked_fixed_graphs", "seconds")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
