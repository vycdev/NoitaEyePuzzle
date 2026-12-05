"""Use the observed triangle direction as a fixed chart selector for W410."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product
import json
from random import Random
from string import ascii_uppercase
from time import perf_counter

from erasures import shape_index
from free_starts import N_NULL, NULL_SEEDS, TEMPLATES, Template, count_distinct_panels, fill, randomize
import replay
from screen import (ARMS, PANELS, PREFIX, WIDTHS, Block, Panel, blocks, compatible, euler_reorder,
                    forecast, gap_arms, load_csv, matching, no_doubles, profile, write_json)

SEED = 20261203470
STAMP = 125


@dataclass(frozen=True)
class Typed:
    raw: Block
    text: tuple
    gap: tuple
    learning: object


def get_orientations(csv_records):
    return tuple(tuple(int(row[2] == "down") for row in rows[1:]) for rows in csv_records.values())


def typed(block, direction, width, left, text):
    start = block.start if left else block.start + width
    gap_start = block.start + len(text) if left else block.start
    cells = tuple(g + STAMP * direction[i] for i, g in enumerate(block.text, start))
    gap = tuple(g + STAMP * direction[i] for i, g in enumerate(block.slot, gap_start))
    return Typed(block, cells, gap, profile(cells, text))


def row_orientations(widths):
    return tuple(i % 2 for row in range(0, len(widths), 2)
                 for i in range(sum(widths[row:row + 2]) // 3))[1:]


def prepare(packet, orientations, template, widths=None):
    rows = []
    for width in WIDTHS:
        left, right, all_blocks = [], [], []
        for is_left, text, rows_out in ((True, template.splash, left), (False, template.reality, right)):
            possible = list(blocks(packet, width, is_left, len(text), free=True))
            all_blocks.append(possible)
            if widths is not None:
                independent = list(replay.windows(packet, widths, width, is_left, len(text), free=True))
                assert possible == [Block(*record) for record in independent]
            for block in possible:
                stamp = typed(block, orientations[block.panel], width, is_left, text)
                if widths is not None:
                    # Decode the stamp at each body position using the raw slices and geometric rows.
                    physical = row_orientations(widths[block.panel])
                    begin = block.start if is_left else block.start + width
                    gap_begin = block.start + len(text) if is_left else block.start
                    alternative = tuple(zip(physical[begin : begin + len(text)], block.text))
                    alt_gap = tuple(zip(physical[gap_begin : gap_begin + width], block.slot))
                    assert tuple(divmod(g, STAMP) for g in stamp.text) == alternative
                    assert tuple(divmod(g, STAMP) for g in stamp.gap) == alt_gap
                    _, conflict = replay.grouped(alternative, text)
                    assert bool(stamp.learning.conflicts) == conflict
                if not stamp.learning.conflicts:
                    rows_out.append((block, stamp))
        rows.append((width, left, right, *all_blocks))
    return rows


def remap(span, renaming):
    evidence = span.learning
    return Typed(span.raw, span.text, span.gap,
                 type(evidence)({glyph: renaming[letter] for glyph, letter in evidence.names.items()},
                                evidence.conflicts, evidence.positions))


def pair_forecast(a, b, reality):
    mask = forecast(a.learning, b.learning)
    exact = all(a.learning.names[b.text[index]] == reality[index] for index in mask)
    return mask, exact


def admissible(a, b, template):
    mask, exact = pair_forecast(a, b, template.reality)
    if not exact:
        return "forecast_conflict", mask
    if len(mask) < 8:
        return "forecast_short", mask
    binding = list(a.learning.names.items()) + list(b.learning.names.items())
    if not compatible(binding, [(a.gap, b.gap)]):
        return "gap_conflict", mask
    if template.separator and any(c == "_" and g in a.gap + b.gap for g, c in binding):
        return "gap_separator", mask
    return "hit", mask


def replay_admissible(a, b, template):
    # Use ordered coordinate pairs as opposite to packed phase codes.
    left = tuple(divmod(g, STAMP) for g in a.text)
    right = tuple(divmod(g, STAMP) for g in b.text)
    lg = tuple(divmod(g, STAMP) for g in a.gap)
    rg = tuple(divmod(g, STAMP) for g in b.gap)
    taught, left_conflict = replay.grouped(left, template.splash)
    reader, right_conflict = replay.grouped(right, template.reality)
    assert not left_conflict and not right_conflict
    mask = tuple(i for i, glyph in enumerate(right) if glyph in taught)
    if any(taught[right[i]] != {template.reality[i]} for i in mask):
        return "forecast_conflict", mask
    if len(mask) < 8:
        return "forecast_short", mask
    if not replay.component_names_compatible(taught, reader, [(lg, rg)]):
        return "gap_conflict", mask
    if template.separator and any("_" in taught.get(g, ()) or "_" in reader.get(g, ()) for g in lg + rg):
        return "gap_separator", mask
    return "hit", mask


def shared_witness(found, template):
    for (a, b, amask), (c, d, cmask) in combinations(found, 2):
        if len({item.raw.panel for item in (a, b, c, d)}) < 4:
            continue
        bind = [(g, name) for item in (a, b, c, d) for g, name in item.learning.names.items()]
        gaps = [(a.gap, b.gap), (c.gap, d.gap)]
        if template.separator:
            all_gaps = set(a.gap + b.gap + c.gap + d.gap)
            if any(name == "_" and glyph in all_gaps for glyph, name in bind):
                continue
        if compatible(bind, gaps):
            return [describe(a, b, amask), describe(c, d, cmask)]
    return None


def describe(a, b, mask):
    return {"splash": [PANELS[a.raw.panel], a.raw.start],
            "reality": [PANELS[b.raw.panel], b.raw.start], "forecast": mask}


def scan(prepared, packet, template, check=False, changes=None):
    tally, diagnostics = {}, {}
    for width, left, right, all_left, all_right in prepared:
        if changes:
            left = [(block, remap(stamp, changes[0])) for block, stamp in left]
            right = [(block, remap(stamp, changes[1])) for block, stamp in right]
        found = {arm: [] for arm in ARMS}
        phases = {arm: Counter() for arm in ARMS}
        indexed = set()
        for arm, lb, rb, a, b in shape_index(left, right):
            status, mask = admissible(a, b, template)
            if check:
                indexed.add((arm, lb.panel, lb.start, rb.panel, rb.start))
                assert (status, mask) == replay_admissible(a, b, template)
            phases[arm][status] += 1
            if status == "hit":
                found[arm].append((a, b, mask))
        for arm, hits in found.items():
            edges = {(a.raw.panel, b.raw.panel) for a, b, _ in hits}
            row = {"count": len(hits), "disjoint": matching(edges)}
            if check:
                assert row["disjoint"] == replay.brute_disjoint(edges)
                row["anchored"] = sum(a.raw.start in packet[a.raw.panel].starts
                                      and b.raw.start in packet[b.raw.panel].starts for a, b, _ in hits)
                row["stages"] = phases[arm]
                row["shared_witness"] = shared_witness(hits, template)
                row["examples"] = [describe(*hit) for hit in hits[:20]]
            tally[f"{template.key}_{arm}_{width}"] = row
        if check:
            other = set()
            max_mask, max_correct = 0, 0
            jointly_compatible = Counter()
            for (lb, a), (rb, b) in product(left, right):
                if lb.panel == rb.panel:
                    continue
                other.update((arm, lb.panel, lb.start, rb.panel, rb.start)
                             for arm in replay.gap_kinds(lb.slot, rb.slot))
                mask, exact = pair_forecast(a, b, template.reality)
                raw = tuple(i for i, glyph in enumerate(b.text) if glyph in a.text)
                reference_exact = all(template.reality[i] == template.splash[j]
                                      for i in raw for j, glyph in enumerate(a.text) if glyph == b.text[i])
                assert mask == raw and exact == reference_exact
                max_mask = max(max_mask, len(mask))
                if exact:
                    max_correct = max(max_correct, len(mask))
                    jointly_compatible[len(mask)] += 1
            assert indexed == other
            diagnostics[width] = {"menu": count_distinct_panels(all_left, all_right),
                                  "valid_splash": len(left), "valid_reality": len(right),
                                  "max_mask_after_unary": max_mask,
                                  "max_correct_mask_after_unary": max_correct,
                                  "chart_compatible_by_forecast_count": jointly_compatible}
    return tally, diagnostics


def ceilings(template):
    return {
        width: {f"{left}{right}": sum(((i + right + width) % 2, char) in {
            ((j + left) % 2, char0) for j, char0 in enumerate(template.splash)
        } for i, char in enumerate(template.reality))
                for left, right in product((0, 1), repeat=2)}
        for width in WIDTHS
    }


def plant_layout(packet, directions, template, width, rng):
    panels = rng.sample(range(len(packet)), 4)
    chosen = []
    for a, b in zip(panels[::2], panels[1::2]):
        x = rng.randrange(1, len(packet[a].body) - width - len(template.splash) + 1)
        w0 = x + len(template.splash)
        slot_phases = directions[a][w0 : w0 + width]
        choices = [y for y in range(1, len(packet[b].body) - width - len(template.reality) + 1)
                   if directions[b][y : y + width] == slot_phases]
        chosen.append((a, x, b, rng.choice(choices)))
    return chosen


def synthesize(packet, directions, inventory, template, arm, width, chosen, rng):
    shape = tuple(range(width)) if arm == "literal" else (0, 1, 0, 1)[:width]
    names = rng.sample("JKQVXZ", max(shape) + 1)
    for draw in range(1, 10_001):
        charts = []
        for _ in range(2):
            keys = rng.sample(inventory, len(inventory))
            charts.append({c: keys[i * 3 : (i + 1) * 3] for i, c in enumerate(ascii_uppercase + "_")})

        def emit(text, track, start, alias=0):
            return tuple(charts[track[i]][c][alias] for i, c in enumerate(text, start))

        planted = []
        for a, x, b, y in chosen:
            x0 = x + len(template.splash)
            y0 = y + width
            whead = emit(template.splash, directions[a], x)
            wtail = emit(template.reality, directions[b], y0)
            slots = "".join(names[i] for i in shape)
            left = emit(slots, directions[a], x0)
            right = emit(slots, directions[b], y, int(arm == "pattern"))
            if not (no_doubles(whead + left) and no_doubles(right + wtail)):
                break
            if x == 1 and whead[0] == 66 or y == 1 and right[0] == 66:
                break
            if arm not in gap_arms(left, right) or (arm == "pattern" and left == right):
                break
            if not profile(whead, template.splash).conflicts:
                break
            planted.extend(((a, x, whead + left), (b, y, right + wtail)))
        else:
            return fill(packet, planted, inventory, rng), draw
    raise RuntimeError("chart draw cap in orientation controls")


def control_footprint(packet, directions, rows):
    rng = Random(SEED)
    inventory = sorted({g for pane in packet for g in pane.body})
    result = []
    for template, arm in product(TEMPLATES, ARMS):
        for ticket in range(6):
            width = 2 + ticket % 3 if arm == "literal" else 3 + ticket % 2
            layout = plant_layout(packet, directions, template, width, rng)
            positive, draws = synthesize(packet, directions, inventory, template, arm, width, layout, rng)
            for panel, row_sizes in zip(positive, rows):
                replay.rebuild_physical(panel.body, row_sizes)
            reversal = {b for _, _, b, _ in layout}
            wrong = tuple(tuple(1 - phase for phase in direction) if p in reversal else direction
                          for p, direction in enumerate(directions))
            counts = []
            for selector in (directions, wrong):
                hits = 0
                for a, x, b, y in layout:
                    lblock = next(block for block in blocks(positive, width, True, len(template.splash), free=True)
                                  if (block.panel, block.start) == (a, x))
                    rblock = next(block for block in blocks(positive, width, False, len(template.reality), free=True)
                                  if (block.panel, block.start) == (b, y))
                    lspan = typed(lblock, selector[a], width, True, template.splash)
                    rspan = typed(rblock, selector[b], width, False, template.reality)
                    if lspan.learning.conflicts or rspan.learning.conflicts:
                        continue
                    status, mask = admissible(lspan, rspan, template)
                    assert (status, mask) == replay_admissible(lspan, rspan, template)
                    hits += status == "hit"
                    if selector == directions:
                        phase_pair = f"{selector[a][x]}{selector[b][y]}"
                        assert len(mask) == ceilings(template)[width][phase_pair]
                counts.append(hits)
            assert counts[0] == 2
            result.append({"template": template.key, "arm": arm, "width": width, "anchors": layout,
                           "chart_draws": draws, "positive_anchors": counts[0], "reversed_anchors": counts[1]})
    assert sum(row["reversed_anchors"] > 0 for row in result) <= 2
    return result


def main():
    before = perf_counter()
    packet, csv_rows = load_csv()
    rows = replay.audit_carriers(packet, csv_rows)
    directions = get_orientations(csv_rows)
    assert directions == tuple(map(row_orientations, rows))
    controls = control_footprint(packet, directions, rows)
    preparations = {template.key: prepare(packet, directions, template, widths=rows) for template in TEMPLATES}
    results, diagnostics = {}, {}
    for template in TEMPLATES:
        settings, summary = scan(preparations[template.key], packet, template, check=True)
        results.update(settings)
        diagnostics[template.key] = summary
    eye_score = max(values["disjoint"] for values in results.values())
    nulls = {}
    for family, seed in NULL_SEEDS.items():
        scores = Counter()
        trials = Random(seed)
        for _ in range(N_NULL):
            rng = Random(trials.getrandbits(64))
            if family == "euler":
                surrogate = tuple(Panel(euler_reorder(p.body, rng, protected=PREFIX), p.starts) for p in packet)
            best = 0
            for template in TEMPLATES:
                if family == "euler":
                    setting, _ = scan(prepare(surrogate, directions, template), surrogate, template)
                else:
                    new_splash, smap = randomize(template.splash, rng)
                    new_reality, rmap = randomize(template.reality, rng)
                    decoy = Template(template.key, new_splash, new_reality, template.separator)
                    setting, _ = scan(preparations[template.key], packet, decoy, changes=(smap, rmap))
                best = max(best, *(v["disjoint"] for v in setting.values()))
            scores[best] += 1
        nulls[family] = {"scores": scores, "tail_numerator": 1 + sum(n for k, n in scores.items() if k >= eye_score),
                         "tail_denominator": N_NULL + 1}
    receipt = {"eye_score": eye_score, "eye": results, "diagnostics": diagnostics, "controls": controls,
               "ceilings": {template.key: ceilings(template) for template in TEMPLATES},
               "nulls": nulls, "seconds": perf_counter() - before}
    write_json("orientation.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("eye_score", "diagnostics", "nulls", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
