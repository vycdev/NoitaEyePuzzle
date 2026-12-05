"""Bound sort direction and tie-order ambiguity on the fixed glyph chart."""

import itertools
import json
import time
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

from order_and_nulls import EMIT, PRIMARY, blocks, local_draws, original_draws
import replay
from support_bounds import PALETTES, PALETTE_STRINGS, exact_deficit, reachable_deficit
from trial import (
    ALPHABET, PLANT_CHART, RANK, RESULTS, decode, pin, read_eyes, synthetic_panel, write_json,
)

SETTINGS = (*PRIMARY, *EMIT)
DIRECTIONS = (("ascending", False), ("descending", True))


@lru_cache(maxsize=131072)
def group_minimum(glyphs, priorities, shifts, palette, descending, emitted):
    unique_priorities = sorted(set(priorities), reverse=descending)
    if emitted:
        grouped = sum((glyph - shift) % 83 not in palette for glyph, shift in zip(glyphs, shifts))
    else:
        grouped = 0
        start = 0
        for label in unique_priorities:
            subshifts = tuple(sorted(s for p, s in zip(priorities, shifts) if p == label))
            block = tuple(sorted(glyphs[start:start + len(subshifts)]))
            grouped += exact_deficit(block, subshifts, palette)
            start += len(subshifts)
        assert start == len(glyphs)

    ordered_priorities = sorted(priorities, reverse=descending)
    graph = tuple(sum(1 << source for source, priority in enumerate(priorities)
                      if priority == ordered_priorities[received]
                      and (glyph - shifts[received if emitted else source]) % 83 in palette)
                  for received, glyph in enumerate(glyphs))
    assert grouped == reachable_deficit(graph)
    return grouped


def shape_blocks(panel, setting, chart_rank):
    for start, end, clock in blocks(panel, setting.reset):
        indices = range(clock, clock + end - start)
        cipher = tuple(chart_rank[glyph] for glyph in panel.raw[start + 2:end + 2])
        sort = tuple(RANK[setting.sort_key[i % len(setting.sort_key)]] for i in indices)
        shift = tuple(RANK[setting.add_key[i % len(setting.add_key)]] for i in indices)
        yield cipher, sort, shift


def panel_bounds(panel, chart_rank, setting):
    totals = {name: [0] * len(PALETTES) for name in ("ascending", "descending", "both_per_block")}
    emitted = setting.mode == "emit_clock"
    for cipher, priority, shift in shape_blocks(panel, setting, chart_rank):
        for i, palette in enumerate(PALETTES):
            per_direction = [group_minimum(cipher, priority, shift, palette, descending, emitted)
                             for _, descending in DIRECTIONS]
            for (name, _), deficit in zip(DIRECTIONS, per_direction):
                totals[name][i] += deficit
            totals["both_per_block"][i] += min(per_direction)
    if emitted:
        identity = decode(panel.raw, panel.pairs, replace(setting, mode="identity"), chart_rank)
        literal = [sum(RANK[letter] not in palette for letter in identity) for palette in PALETTES]
        assert all(totals[name] == literal for name in totals)
    return totals


def binary_ties():
    cases = 0
    examples = 0
    palette = frozenset((0, 1, 29))
    for width in range(1, 5):
        shifts = tuple((0, 1, 27)[i % 3] for i in range(width))
        orders = list(itertools.permutations(range(width)))
        for priorities in itertools.product((0, 1), repeat=width):
            for descending in (False, True):
                priority_order = sorted(priorities, reverse=descending)
                legal = [perm for perm in orders if [priorities[i] for i in perm] == priority_order]
                for glyphs in itertools.product((0, 27, 82), repeat=width):
                    for emitted in (False, True):
                        brute = min(sum((glyphs[j] - shifts[j if emitted else i]) % 83 not in palette
                                        for j, i in enumerate(order)) for order in legal)
                        assert brute == group_minimum(glyphs, priorities, shifts, palette, descending, emitted)
                        cases += 1
                        examples += len(legal) > 1
    return {"enumerated_cases": cases, "cases_multiple_tie_orders": examples}


def plant_encoding(text, setting, widths, descending):
    """Physical plants reverse the tie order deliberately."""
    data = [124, 66]
    sizes = [len(text)] if setting.reset == "body" else list(widths[1:])
    offset = 0
    for size in sizes:
        for start in range(0, size, 9):
            # Insert descending source indices in stable buckets by key letter.
            stop = min(size, start + 9)
            cells = {}
            for source in reversed(range(start, stop)):
                rank = replay.LETTER_RANK[setting.sort_key[source % len(setting.sort_key)]]
                cells.setdefault(rank, []).append(source)
            ordered = [source for rank in sorted(cells, reverse=descending) for source in cells[rank]]
            for emit, source in enumerate(ordered, start):
                t = emit if setting.mode == "emit_clock" else source
                shift = replay.LETTER_RANK[setting.add_key[t % len(setting.add_key)]]
                glyph_rank = (replay.LETTER_RANK[text[offset + source]] + shift) % 83
                data.append(PLANT_CHART[glyph_rank])
        offset += size
    assert offset == len(text)
    return tuple(data)


def check_plant_inverse(panel, setting, chart_rank, descending):
    plain = []
    for cipher, priorities, shifts in shape_blocks(panel, setting, chart_rank):
        direction = -1 if descending else 1
        source_order = sorted(range(len(cipher)), key=lambda i: (direction * priorities[i], -i))
        block = [""] * len(cipher)
        for emitted, source in enumerate(source_order):
            shift = shifts[emitted if setting.mode == "emit_clock" else source]
            block[source] = ALPHABET[(cipher[emitted] - shift) % 83]
        plain.extend(block)
    return "".join(plain)


def controls():
    checked = binary_ties()
    checked["bilingual_plant_panels"] = 0
    rank = {glyph: i for i, glyph in enumerate(PLANT_CHART)}
    for s in SETTINGS:
        for d, reverse in DIRECTIONS:
            for text in ("THE KEEPER CROSSED THE BRIDGE TO THE MILL AND CARRIED A LANTERN",
                         "ILLALLA PALASIMME METSÄSTÄ JA KULJIMME SILLAN YLI MYLLYLLE"):
                for remainder in range(9):
                    plain = text + " " * ((remainder - len(text)) % 9)
                    widths = (2, *range(1, 10), len(plain) - 45)
                    raw = plant_encoding(plain, s, widths, reverse)
                    panel = synthetic_panel("positive", raw, widths)
                    bounds = panel_bounds(panel, rank, s)
                    assert check_plant_inverse(panel, s, rank, reverse) == plain
                    assert bounds[d] == [0] * len(PALETTES)
                    checked["bilingual_plant_panels"] += 1
    return checked


def census(panels, chart, detailed=False):
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    answer = {}
    for setting in SETTINGS:
        rows = {panel.name: panel_bounds(panel, chart_rank, setting) for panel in panels}
        pooled = {name: list(map(sum, zip(*(v[name] for v in rows.values()))))
                  for name in ("ascending", "descending", "both_per_block")}
        answer[setting.label] = {"packet": pooled, "per_panel": rows} if detailed else pooled
    return answer


def main():
    start = time.perf_counter()
    validation = controls()
    panels, chart = read_eyes()
    eye = census(panels, chart, detailed=True)
    earlier = json.loads((RESULTS / "support_bounds.json").read_text(encoding="utf-8"))
    for setting in SETTINGS:
        label = setting.label
        literal = earlier["literal_counts_by_panel"][label]
        key = label.rsplit("/", 1)[0] + "/primary"
        any_order = earlier["eye"][key]["fixed_chart"]
        for name, result in eye[label]["per_panel"].items():
            assert all(a <= b <= c for a, b, c in zip(any_order[name], result["both_per_block"],
                                                      literal[name]))
    null_tables = {}
    for label, generator in (("original", original_draws), ("block_preserving", local_draws)):
        null_tables[label] = [{"draw": draw, "bounds": census(control, chart) if control else "UNKNOWN"}
                              for draw, _, control, _ in generator(panels)]
    receipt = {"command": "python3 -B scripts/work/W356/tie_bounds.py", "source": pin(Path(__file__)),
               "palettes": dict(PALETTE_STRINGS), "validation": validation, "eye": eye,
               "nulls": null_tables, "distinct_checked_group_graphs": group_minimum.cache_info().misses,
               "seconds": time.perf_counter() - start}
    write_json(RESULTS / "tie_bounds.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("validation", "distinct_checked_group_graphs", "seconds")},
                     indent=2))


if __name__ == "__main__":
    main()
