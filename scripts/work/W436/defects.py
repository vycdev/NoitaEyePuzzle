"""Exact edit distance to an 83-rank inventory with no fitted maps as outputs."""

from collections import Counter
import itertools
import json
from pathlib import Path
import random
import time

import palette
import phases
import replay
import trial


def phase_subset(planes, limit):
    equal, below = palette.PHASE_MASK, 0
    for i in reversed(range(max(len(planes), limit.bit_length()))):
        ones = planes[i] if i < len(planes) else 0
        if limit & (1 << i):
            below |= equal & ~ones
            equal &= ones
        else:
            equal &= ~ones
    yield from (i for i in range(50) if (below | equal) & (1 << i))


def digit_neighbors(rank):
    for weight in (25, 5, 1):
        previous = rank // weight % 5
        for digit in range(5):
            if previous != digit:
                yield rank + (digit - previous) * weight


def edit_stats(ranks, body_index):
    frequencies = Counter(ranks)
    ranked = sorted(frequencies.values())
    cost = sum(ranked[:max(0, len(ranked) - 83)])
    pupils = outside_opening = 0
    if cost == 1:
        for i, rank in enumerate(ranks):
            if frequencies[rank] == 1 and any(x in frequencies for x in digit_neighbors(rank)):
                pupils += 1
                outside_opening += body_index[i] >= trial.PREFIX
    return len(frequencies), cost, pupils, outside_opening


def independent_edit_stats(ranks, body_index):
    frequencies = Counter(ranks)
    cost = len(ranks) - sum(value for _, value in frequencies.most_common(83))
    pupils = outside_opening = 0
    if cost == 1:
        glyphs = {rank: (rank // 25, rank // 5 % 5, rank % 5) for rank in frequencies}
        for i, rank in enumerate(ranks):
            if frequencies[rank] == 1:
                own = glyphs[rank]
                close = any(sum(a != b for a, b in zip(own, digits)) == 1 for digits in glyphs.values())
                if close:
                    pupils += 1
                    outside_opening += body_index[i] >= trial.PREFIX
    return len(frequencies), cost, pupils, outside_opening


def qualify():
    target = tuple(range(83)) * 2
    singleton = target + (83,)
    all_repeated = singleton + (83,)
    isolated_rank = 124
    outsiders = {*digit_neighbors(isolated_rank), isolated_rank}
    isolated = tuple(i for i in range(125) if i not in outsiders)[:83] * 2 + (isolated_rank,)
    for ranks, expect in ((target, (83, 0, 0, 0)), (singleton, (84, 1, 1, 1)),
                          (all_repeated, (84, 2, 0, 0)), (isolated, (84, 1, 0, 0))):
        indices = tuple(range(1, len(ranks) + 1))
        assert edit_stats(ranks, indices) == expect == independent_edit_stats(ranks, indices)
    return 4


def layout_inputs(panels, layout, phase):
    source = []
    phase_bit = 1 << phase
    for panel, selectors in zip(panels, layout):
        for rank, branches in zip(panel.ranks[2:], selectors):
            selected = next(number for number, choices in branches if choices & phase_bit)
            source.append((rank, selected))
    return source


def physical_inputs(panels, restart, held):
    packed = []
    for panel in panels:
        for triangle in replay.shape_triangles(panel.widths)[2:]:
            coords = [replay.clock_index(panel.widths, row, col, restart, held) for row, col in triangle]
            digits = [panel.rows[row][col] for row, col in triangle]
            packed.append(tuple(zip(coords, digits)))
    return packed


def physical_values(physical, bits, phase, relative):
    ranks = []
    for triangle in physical:
        digits = "".join(str(relative[digit] if bits[(index + phase) % 50] else digit)
                         for index, digit in triangle)
        ranks.append(int(digits, 5))
    return ranks


def census(panels, clocks, root_min, deadline):
    candidates = []
    indexes = tuple(i for panel in panels for i in range(1, len(panel.ranks) - 1))
    first_traces = 0
    seen_minimum = 125
    for setting, held, layout in clocks:
        if time.process_time() >= deadline:
            raise RuntimeError("Capped: 900 seconds CPU")
        source = palette.packed_sources(panels, layout)
        collected = []
        for relative in palette.REMAPS:
            profile = palette.phase_count_planes(source, palette.MOVES[relative])
            local_minimum, _ = palette.min_and_passes(profile)
            seen_minimum = min(seen_minimum, local_minimum)
            collected.append((relative, local_minimum, profile))
        candidates.append((setting, held, layout, collected))
    assert seen_minimum == root_min

    def inspect(cutoff, previous):
        checked = 0
        for clock_number, (setting, held, layout, records) in enumerate(candidates):
            cache = {}
            physical = None
            if time.process_time() >= deadline:
                raise RuntimeError("Capped: 900 seconds CPU")
            for relative, local_minimum, profile in records:
                if local_minimum > cutoff:
                    continue
                rank_lookups = palette.DIRECT[relative]
                for phase in phase_subset(profile, cutoff):
                    key = (clock_number, relative, phase)
                    if key in previous:
                        continue
                    if phase not in cache:
                        cache[phase] = layout_inputs(panels, layout, phase)
                    if physical is None:
                        physical = physical_inputs(panels, setting.restart, held)
                    ranks = [rank_lookups[selector][rank] for rank, selector in cache[phase]]
                    check = physical_values(physical, setting.bits, phase, relative)
                    assert check == ranks
                    metrics = edit_stats(ranks, indexes)
                    assert independent_edit_stats(check, indexes) == metrics
                    previous[key] = metrics
                    checked += 1
        return checked

    checked = {}
    first_traces = inspect(root_min, checked)
    assert first_traces
    assert all(value[0] == root_min for value in checked.values())
    upper = min(cost for _, cost, _, _ in checked.values())
    inspect(83 + upper, checked)
    best = min(value[1] for value in checked.values())
    winners = [value for value in checked.values() if value[1] == best]
    return {"minimum_distinct": root_min, "initial_edit_upper_bound": upper,
            "all_exact_multiplicity_checks": len(checked), "min_support_multiplicity_checks": first_traces,
            "minimum_triangle_edits": best, "number_of_edit_optimal_declarations": len(winners),
            "one_pupil_declarations": sum(pupils > 0 for _, _, pupils, _ in winners),
            "one_pupil_declarations_with_postopening_site": sum(outside > 0 for _, _, _, outside in winners)}


def main():
    start, wall, cpu = trial.utc(), time.perf_counter(), time.process_time()
    deadline = cpu + 900
    qualification = qualify()
    panels = trial.load_eye()
    phase_path = trial.RESULTS / "palette.json"
    capacity = json.loads(phase_path.read_bytes())
    literal_path = trial.RESULTS / "literal.json"
    literal = json.loads(literal_path.read_bytes())
    clocks = []
    for setting, held in itertools.product((s for s in trial.MENU[:-1] if s.sign == 1), (False, True)):
        layout, _ = phases.compiled_layout(panels, setting.bits, setting.restart, held)
        clocks.append((setting, held, layout))
    eye = census(panels, clocks, capacity["eye"]["minimum_distinct"], deadline)
    print(f"Eye 83-glyph defect bound: {eye}", flush=True)

    master, nulls = random.Random(trial.SEED), {}
    for family in ("histogram", "euler"):
        nulls[family] = []
        for i, (packet, record) in enumerate(trial.control_packets(panels, master, family)):
            stored = literal["nulls"][family][i]
            assert all(stored[key] == value for key, value in record.items())
            result = census(packet, clocks, capacity["nulls"][family][i]["minimum_distinct"], deadline)
            nulls[family].append(result)
            if (i + 1) % 13 == 0:
                print(f"{family}: {i+1}/{trial.DRAWS} full defect menus", flush=True)

    protocol = trial.NOTE.read_text(encoding="utf-8").split(
        "### Follow-up 7 — Count the defects needed to fit 83 glyphs\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    trial.dump(trial.RESULTS / "defects.json", {
        "start": start, "end": trial.utc(), "wall_seconds": time.perf_counter() - wall,
        "cpu_seconds": time.process_time() - cpu, "cpu_cap": 900, "capacity_receipt": trial.pin(phase_path),
        "declarations": capacity["declarations"], "qualification_fixtures": qualification,
        "protocol_sha256": trial.digest(protocol.encode("utf-8")), "code": trial.pin(Path(__file__).resolve()),
        "regenerate": "python3 -B scripts/work/W436/defects.py", "eye": eye, "nulls": nulls,
    })


if __name__ == "__main__":
    main()
