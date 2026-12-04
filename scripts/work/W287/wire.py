"""Lower-bound off-palette glyph counts without fitting a ciphertext chart."""

import random
import time
from collections import Counter
from itertools import combinations, permutations

import replay
from passages import PASSAGES
from trial import (ALPHABET, ASSIGNMENTS, MENU, NAMES, NULL_SEED, PALETTE, RESULTS, apply,
                   decode, forward, protocol_digest, read_eye, shifted, write_json)

SIZE = len(ALPHABET)
PALETTES = (PALETTE, PALETTE + ".,", PALETTE + ".,!?-'\":;/")
PALETTE_RANKS = tuple(tuple(ALPHABET.index(c) for c in palette) for palette in PALETTES)


def forward_costs(body, frame, setting, allowed):
    sector, phase = setting.driver(frame)
    covered = {glyph: [0] * SIZE for glyph in set(body)}
    for t, glyph in enumerate(body):
        counts = covered[glyph]
        for rank in allowed:
            rank_on_wire = apply(rank, t + phase, sector, setting.order)
            counts[rank_on_wire] += 1
    totals = Counter(body)
    return {glyph: [totals[glyph] - hits for hits in counts] for glyph, counts in covered.items()}


def inverse_costs(raw, driver, setting, allowed):
    quotient, sector = divmod(driver, 8)
    phase = quotient if setting.phased else 0
    effective_sector = 7 - sector if setting.complement else sector
    inverse = []
    for clock in range(SIZE):
        images = replay.permutation(clock, effective_sector, setting.reverse)
        inverse.append(tuple(images.index(value) for value in range(SIZE)))
    accepted = set(allowed)
    outside = {}
    for position, glyph in enumerate(raw[1:]):
        misses = outside.setdefault(glyph, [0] * SIZE)
        for rank, plain in enumerate(inverse[(position + phase) % SIZE]):
            misses[rank] += plain not in accepted
    return outside


def combine_costs(tables):
    size = len(next(iter(tables[0].values())))
    combined = {}
    for costs in tables:
        for glyph, row in costs.items():
            total = combined.setdefault(glyph, [0] * size)
            for rank, misses in enumerate(row):
                total[rank] += misses
    return combined


def collapse(tables):
    return {glyph: min(costs) for glyph, costs in combine_costs(tables).items()}


def supplied_controls():
    rng = random.Random(NULL_SEED + 3)
    counts = Counter()
    for setting_number, setting in enumerate(MENU):
        for arm in (0, 1):
            wire = tuple(rng.sample(range(125), SIZE))
            chart_rank = {glyph: rank for rank, glyph in enumerate(wire)}
            allowed = PALETTE_RANKS[arm]
            costs = []
            for j in range(len(NAMES)):
                frame = (j * 9 + 1 + 4 * arm) % 83
                passage = PASSAGES[(j + arm) % 2][(setting_number + j) % 8]
                text = "".join(c for c in passage if c in PALETTES[arm])
                assert text
                body = forward(text, frame, setting, wire)
                assert decode(body, frame, setting, chart_rank) == text
                primary = forward_costs(body, frame, setting, allowed)
                independent = inverse_costs((frame,) + body, frame, setting, allowed)
                assert primary == independent
                assert all(row[chart_rank[glyph]] == 0 for glyph, row in primary.items())
                costs.append(primary)
                counts["bodies"] += 1
            assert sum(collapse(costs).values()) == 0
            counts["packets"] += 1
    alternating = (37, 89) * SIZE
    alternating_misses = []
    for ranks in PALETTE_RANKS:
        primary = forward_costs(alternating, 0, MENU[0], ranks)
        independent = inverse_costs((0,) + alternating, 0, MENU[0], ranks)
        assert primary == independent
        witness = collapse([primary])
        assert min(witness.values()) > 0
        alternating_misses.append(sum(witness.values()))
    foil = {1: [1, 1, 0, 1, 1], 3: [1, 1, 0, 1, 1]}
    assert sum(collapse([foil]).values()) == 0
    foil_bijections = [chart for chart in permutations(range(5))
                       if sum(row[chart[glyph]] for glyph, row in foil.items()) == 0]
    assert not foil_bijections
    return {**counts, "seed": NULL_SEED + 3,
            "alternating_lower_bounds": alternating_misses,
            "tiny_foil_local_misses": 0, "tiny_foil_bijections_tested": 120,
            "tiny_foil_bijective_solutions": len(foil_bijections)}


def certificate(glyph, misses, indices, source, physical):
    sites = []
    for panel_index in indices:
        geometry = physical[panel_index]
        for body_index, value in enumerate(source[panel_index][1:]):
            if value == glyph:
                # The leading coordinate is the up-left or down-right anchor.
                r, c = geometry.triangles[body_index + 1][0]
                sites.append([panel_index, body_index, r, c])
    return [glyph, misses, sites]


def summarize(costs, source, physical):
    panel_indices = tuple(range(len(source)))
    scopes = {
        "single": [(i,) for i in panel_indices],
        "pairs": list(combinations(panel_indices, 2)),
        "joint": [panel_indices],
    }
    results = {}
    for group, members in scopes.items():
        bounds = {}
        for indices in members:
            per_glyph = collapse([costs[index] for index in indices])
            total = sum(per_glyph.values())
            unavoidable = [glyph for glyph in sorted(per_glyph) if per_glyph[glyph]]
            entry = {"outside_at_least": total, "glyphs_with_unavoidable_misses": len(unavoidable)}
            if unavoidable and group == "pairs":
                glyph = unavoidable[0]
                entry["certificate"] = certificate(glyph, per_glyph[glyph], indices, source, physical)
            bounds["/".join(NAMES[index] for index in indices)] = entry
        results[group] = bounds
    return results


def scan(source, physical):
    frames = tuple(row[0] for row in source)
    menu = {}
    for assignment, drivers in zip(ASSIGNMENTS, (frames, shifted(frames))):
        for setting in MENU:
            label = "/".join((*setting.rule, assignment))
            panels = {}
            for palette in PALETTE_RANKS:
                matched = []
                for raw, geometry, driver in zip(source, physical, drivers):
                    primary = forward_costs(raw[1:], driver, setting, palette)
                    checked = inverse_costs(geometry.glyphs, driver, setting, palette)
                    assert primary == checked, (label, len(palette))
                    matched.append(primary)
                panels[len(palette)] = summarize(matched, source, physical)
            menu[label] = panels
    return menu


def main():
    begin = time.perf_counter()
    protocol = protocol_digest("## Follow-up 3 as fixed before running")
    controls = supplied_controls()
    source, physical, pins = read_eye()
    scenarios = scan(source, physical)
    write_json(RESULTS / "wire.json", {
        "command": "python3 -B scripts/work/W287/wire.py", "protocol_sha256": protocol,
        "pins": pins, "controls": controls, "palettes": PALETTES, "scenarios": scenarios,
        "witness_site_columns": ["panel_in_natural_order", "body_index", "physical_row", "physical_column"],
        "seconds": time.perf_counter() - begin,
    }, indent=None)
    for k in (30, 32, 40):
        for group in ("single", "pairs", "joint"):
            for assignment in ASSIGNMENTS:
                floors = [row["outside_at_least"] for key, scenario in scenarios.items()
                          if key.endswith("/" + assignment)
                          for row in scenario[k][group].values()]
                print(k, assignment, group, min(floors), max(floors), floors.count(0), len(floors))


if __name__ == "__main__":
    main()
