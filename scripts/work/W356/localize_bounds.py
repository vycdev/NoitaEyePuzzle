"""Locate fixed-order common-chart contradictions without solving for the chart."""

import json
import time
from collections import defaultdict
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

from fixed_order_bounds import SETTINGS, best_cut
from order_and_nulls import blocks, emit_encode, local_draws, original_draws
from physical_audit import reference_route
import replay
from support_bounds import PALETTES, translated_set
from trial import PLANT_CHART, RANK, RESULTS, decode_plan, pin, read_eyes, synthetic_panel, write_json

PALETTE = PALETTES[-1]


@lru_cache(maxsize=None)
def independently_allowed(shifts):
    return frozenset(rank for rank in range(83)
                     if all((rank - shift) % 83 in PALETTE for shift in shifts))


def routes(panel, setting):
    if setting.mode != "emit_clock":
        first = decode_plan(setting, panel.pairs[2:])
    else:
        placement = decode_plan(replace(setting, mode="zero"), panel.pairs[2:])
        first = tuple((placement[pos][0], RANK[setting.add_key[(clock + pos - start) % len(setting.add_key)]])
                      for start, end, clock in blocks(panel, setting.reset) for pos in range(start, end))
    assert first == reference_route(setting, panel.raw_widths)
    return first


def panel_domains(panel, setting, interior=False):
    ledger = defaultdict(set)
    sides = (23, len(panel.raw) - 2 - 9) if interior else (0, len(panel.raw) - 2)
    for glyph, (source, shift) in zip(panel.raw[2:], routes(panel, setting)):
        if sides[0] <= source < sides[1]:
            ledger[glyph].add(shift)
    via_bits = {}
    via_direct = {}
    for glyph, changes in ledger.items():
        legal = (1 << 83) - 1
        for shift in changes:
            legal &= translated_set(PALETTE, (shift,))
        via_bits[glyph] = legal
        via_direct[glyph] = independently_allowed(tuple(sorted(changes)))
        assert legal == sum(1 << rank for rank in via_direct[glyph])
    return via_bits, via_direct


def intersect_domains(left, right):
    merged = left.copy()
    for glyph, domain in right.items():
        merged[glyph] = merged[glyph] & domain if glyph in merged else domain
    return merged


def validate_cut(cut, direct_arms):
    if cut is None:
        return None
    labels, mask, deficit = cut
    union = set()
    for glyph in labels:
        shared = set(range(83))
        for arm in direct_arms:
            if glyph in arm:
                shared.intersection_update(arm[glyph])
        union.update(shared)
    assert mask == sum(1 << rank for rank in union)
    assert deficit == len(labels) - len(union) > 0
    return {"labels": labels, "ranks": sorted(union), "deficit": deficit}


def census(panels, setting):
    domains = [panel_domains(panel, setting) for panel in panels]
    sizes = {i: {"subsets": 0, "direct_cuts": 0, "direct_or_inherited_cuts": 0}
             for i in range(1, len(panels) + 1)}
    done = {0: {}}
    confirmed = {0: False}
    smallest = []
    for subset in range(1, 1 << len(panels)):
        indices = [i for i in range(len(panels)) if subset & (1 << i)]
        local = done[subset ^ (1 << indices[0])]
        merged = intersect_domains(local, domains[indices[0]][0])
        done[subset] = merged
        cut = validate_cut(best_cut(merged), [domains[i][1] for i in indices])
        inherited = any(confirmed[subset ^ (1 << i)] for i in indices)
        confirmed[subset] = inherited or cut is not None
        counts = sizes[len(indices)]
        counts["subsets"] += 1
        counts["direct_cuts"] += cut is not None
        counts["direct_or_inherited_cuts"] += confirmed[subset]
        if cut is not None and not inherited:
            smallest.append({"panels": [panels[i].name for i in indices], "witness": cut})
    assert sum(row["subsets"] for row in sizes.values()) == (1 << len(panels)) - 1
    return {"by_subset_size": sizes, "inclusion_minimal_cuts": smallest,
            "smallest_panel_count": min((len(row["panels"]) for row in smallest), default=None)}


def interiors(panels, setting):
    combined = {}
    domains = [panel_domains(panel, setting, interior=True) for panel in panels]
    for mask, _ in domains:
        combined = intersect_domains(combined, mask)
    cut = validate_cut(best_cut(combined), [table for _, table in domains])
    return {"payload_cells_used": sum(len(panel.raw) - 2 - 32 for panel in panels),
            "labels_seen": len(combined), "largest_witness_deficit": cut["deficit"] if cut else 0,
            "witness": cut}


def controls():
    chart = tuple(reversed(PLANT_CHART))
    texts = ("WE WALKED PAST THE OLD MILL, AND THE KEEPER OPENED THE GATE.",
             "KULJIMME VANHAN MYLLYN OHI, JA MYLLÄRI AVASI PORTIN.")
    checks = 0
    for setting in SETTINGS:
        panels = []
        for name, text in zip(("English", "Finnish"), texts):
            widths = (8, 13, len(text) + 2 - 21)
            encode = emit_encode if setting.mode == "emit_clock" else replay.encode
            panels.append(synthetic_panel(name, encode(text, setting, chart, widths, 124), widths))
        assert census(panels, setting)["smallest_panel_count"] is None
        assert interiors(panels, setting)["witness"] is None
        checks += 1
    return checks


def main():
    start = time.perf_counter()
    checks = controls()
    panels, _ = read_eyes()
    weighted = json.loads((RESULTS / "fixed_order_bounds.json").read_text(encoding="utf-8"))["eye"]
    eye = {}
    for setting in SETTINGS:
        subset = census(panels, setting)
        crop = interiors(panels, setting)
        full = weighted[setting.label]["packet"]["also_w004_lowercase"]
        first_cut = next((cut for cut in full["positive_threshold_cuts"]
                          if cut["at_least_this_many_violations"] == 1), None)
        assert subset["by_subset_size"][9]["direct_cuts"] == int(first_cut is not None)
        if crop["witness"]:
            full_domains = {}
            for panel in panels:
                complete, _ = panel_domains(panel, setting)
                full_domains = intersect_domains(full_domains, complete)
            union = 0
            for glyph in crop["witness"]["labels"]:
                union |= full_domains[glyph]
            assert union & ~sum(1 << rank for rank in crop["witness"]["ranks"]) == 0
        eye[setting.label] = {"full_panels": subset, "interiors": crop}
    matched = {}
    for name, draws in (("original", original_draws), ("block_preserving", local_draws)):
        report = []
        for draw, _, control, _ in draws(panels):
            if control is None:
                report.append({"draw": draw, "status": "UNKNOWN"})
                continue
            crops = {setting.label: interiors(control, setting)["largest_witness_deficit"]
                     for setting in SETTINGS}
            note = {"draw": draw, "interior_witness_deficits": crops}
            if draw in (1, 39):
                note["subset_counts"] = {setting.label: census(control, setting)["by_subset_size"]
                                         for setting in SETTINGS}
            report.append(note)
        matched[name] = report
    receipt = {"command": "python3 -B scripts/work/W356/localize_bounds.py", "source": pin(Path(__file__)),
               "bilingual_control_pairs": checks, "eye": eye, "nulls": matched,
               "seconds": time.perf_counter() - start}
    write_json(RESULTS / "localize_bounds.json", receipt)
    print(json.dumps({"control_pairs": checks, "seconds": receipt["seconds"], "eye": {
        name: {"smallest_panel_count": row["full_panels"]["smallest_panel_count"],
               "pairs_with_a_cut": row["full_panels"]["by_subset_size"][2]["direct_or_inherited_cuts"],
               "interior_deficit": row["interiors"]["largest_witness_deficit"]}
        for name, row in eye.items()
    }}, indent=2))


if __name__ == "__main__":
    main()
