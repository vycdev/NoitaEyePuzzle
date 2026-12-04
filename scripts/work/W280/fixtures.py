"""Supplied-page plants and paired tag-displacement controls for W280."""

from __future__ import annotations

import random
from collections import Counter
from itertools import accumulate, chain

from physical import LAYOUTS, PANEL_LABELS, Panel, make_geometry, paint
from selector import assess_sheet, digits_text, layout_name, payload_and_reencode, replay_panel, scan_panel

PLANT_SEED = 28020261204
PLANT_FRAME = (2, 3, 1)


def panel_geometry(body_sizes):
    framed_sizes = (body_sizes[0] + 1,) + tuple(body_sizes[1:])
    row_lengths = []
    for size in framed_sizes:
        runs, partial = divmod(size, 2)
        row_lengths.extend((3 * runs + 2 * partial, 3 * runs + partial))
    return make_geometry(row_lengths)


def plant_panel(geometry, reverse, pupils):
    assert len(pupils) == 3 * sum(geometry.pair_sizes)
    canonical = tuple(pupils[start:start + 3][::-1] if reverse else pupils[start:start + 3]
                      for start in range(0, len(pupils), 3))
    ends = (0,) + tuple(accumulate(geometry.pair_sizes))
    pairs = tuple(canonical[start:end] for start, end in zip(ends, ends[1:]))
    return Panel(geometry, pairs, paint(geometry, pairs, PLANT_FRAME))


def group(tag, payload, back):
    return payload + tag if back else tag + payload


def displace(groups, cuts, back):
    shifted = list(groups)
    tag_slice = slice(3, 5) if back else slice(0, 2)
    changed_indices = []
    for start, end in zip(cuts, cuts[1:]):
        eligible = []
        for index in range(start + 2, end - 2):
            digits = groups[index]
            rotated = digits[1:] + digits[:1] if back else digits[-1:] + digits[:-1]
            if digits[tag_slice] != rotated[tag_slice]:
                eligible.append((index, rotated))
        assert len(eligible) >= 2 and eligible[-1][0] >= eligible[0][0] + 2
        for index, rotated in (eligible[0], eligible[-1]):
            assert Counter(rotated) == Counter(groups[index])
            shifted[index] = rotated
            changed_indices.append(index)
    return shifted, changed_indices


def qualify_boundaries():
    # Expect the specified placement to behave correctly at its real physical seam.
    cases = (
        ("minimum two groups each", (4, 4), 2, (2,), True),
        ("one pupil before seam", (4, 4), 1, (2,), False),
        ("one pupil after seam", (4, 5), 3, (2,), False),
        ("one group before seam", (2, 6), 1, (1,), False),
        ("one group after seam", (5, 2), 0, (3,), False),
        ("one of two eligible seams", (5, 5, 8), 0, (6,), True),
        ("two eligible transitions", (5, 5, 8), 0, (3, 6), False),
    )
    results = []
    for label, sizes, phase, changes, expect_change in cases:
        geometry = panel_geometry(sizes)
        count, tail = divmod(3 * sum(sizes) - phase, 5)
        tags = tuple((1, sum(cut <= index for cut in changes)) for index in range(count))
        for reverse, back in LAYOUTS:
            groups = tuple(group(tag, (4, 0, 2), back) for tag in tags)
            pupils = (3,) * phase + tuple(chain.from_iterable(groups)) + (2,) * tail
            panel = plant_panel(geometry, reverse, pupils)
            scanned = scan_panel(panel)
            replay_panel(panel, scanned)
            placement = scanned[reverse, back][phase]
            assert not placement.constant
            assert placement.changes == (changes if expect_change else ())
        results.append({"case": label, "layouts_passed": 4, "physical_seams": geometry.seams,
                        "phase": phase, "tags": [digits_text(tag) for tag in tags]})
    return results


def qualify():
    rng = random.Random(PLANT_SEED)
    rows = []
    for sheet in range(16):
        layout = LAYOUTS[sheet // 4]
        reverse, back = layout
        recipe = sheet % 4
        clean_panels, shifted_panels, answers = [], [], []
        for index, label in enumerate(PANEL_LABELS):
            changed = (False, True, index % 2 == 0, index % 2 == 1)[recipe]
            geometry = panel_geometry((25, 26, 26, 26, 26, 16 + (sheet * 7 + index * 3) % 10))
            phase = (sheet + index) % 5
            body_length = 3 * sum(geometry.pair_sizes)
            count, remainder = divmod(body_length - phase, 5)
            seams = [seam for seam in geometry.seams if seam % 5 == phase]
            assert len(seams) == 1
            cut = (seams[0] - phase) // 5 if changed else None
            pages = tuple(divmod(value, 5) for value in rng.sample(range(25), 2))
            payload = tuple(tuple(rng.randrange(5) for _ in range(3)) for _ in range(count))
            groups = [group(pages[cut is not None and pos >= cut], triple, back)
                      for pos, triple in enumerate(payload)]
            prefix = tuple(rng.randrange(5) for _ in range(phase))
            tail = tuple(rng.randrange(5) for _ in range(remainder))
            bounds = (0, count) if cut is None else (0, cut, count)
            shifted, modified = displace(groups, bounds, back)
            clean_panels.append(plant_panel(geometry, reverse, prefix + tuple(chain.from_iterable(groups)) + tail))
            shifted_panels.append(plant_panel(geometry, reverse, prefix + tuple(chain.from_iterable(shifted)) + tail))
            answers.append((label, phase, cut, payload, modified, pages[:len(bounds) - 1]))

        positive, _, scan, _ = assess_sheet(clean_panels)
        negative, _, shifted_scan, _ = assess_sheet(shifted_panels)
        assert positive == 9 and negative == 0
        for panel, placements, shifted_placements, answer in zip(clean_panels, scan, shifted_scan, answers):
            label, phase, cut, payload, modified, pages = answer
            observed = placements[layout][phase]
            assert observed.constant == (cut is None)
            assert observed.changes == (() if cut is None else (cut,))
            expected_tags = (pages[0],) * len(payload) if cut is None else (
                (pages[0],) * cut + (pages[1],) * (len(payload) - cut)
            )
            assert observed.tags == expected_tags
            assert payload_and_reencode(panel, layout, observed) == payload
            assert not any(placed.compatible for settings in shifted_placements.values() for placed in settings)
            rows.append({"sheet": sheet, "panel": label, "layout": layout_name(layout), "phase": phase,
                         "change_after_groups": cut, "group_count": len(payload), "tail": len(observed.tail),
                         "pages": [digits_text(tag) for tag in pages], "shifted_groups": modified})
    return {"seed": PLANT_SEED, "clean_placements_replayed": len(rows),
            "shifted_panels_without_any_fit": len(rows), "plants": rows,
            "boundary_cases": qualify_boundaries()}
