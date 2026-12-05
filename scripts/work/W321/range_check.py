"""W321 follow-up: exact rank obstructions with additional cuts and resets."""

import argparse
import json
import random
import time
from itertools import permutations, product

import controls
import replay
from routing import DIGITS, FRAMINGS, NAMES, ORDER, PRIMARY
from trial import RESULTS, load_eye, utc_now, write_json

CAP_SECONDS = 900
LEVELS = tuple(product(range(11), permutations((0, 1, -1))))
LEADS = range(1, 12)
WHOLE = (1, 1, 1)


def route_from_order(width, rotation):
    ordered = tuple(i for i in ORDER[rotation:] + ORDER[:rotation] if i < width)
    back = tuple(ordered.index(i) for i in range(width))
    return {0: tuple(range(width)), 1: ordered, -1: back}


def pull_tables(width):
    routes = []
    for rotation, roles in LEVELS:
        route = route_from_order(width, rotation)
        routes.append(tuple(zip(*(route[role] for role in roles))))
    return routes


def scatter_tables(width, rotation):
    positions = sorted(range(width), key=lambda k: (replay.PRIORITY[k] - rotation) % 11)
    targets = [0] * width
    for order, natural in enumerate(positions):
        targets[natural] = order
    return {0: tuple(range(width)), 1: tuple(targets), -1: tuple(positions)}


def scatter(glyphs, roles, table):
    out = [[None] * 3 for _ in glyphs]
    for lane, role in enumerate(roles):
        for source, target in enumerate(table[role]):
            out[target][lane] = glyphs[source][lane]
    return [int("".join(digits), 5) for digits in out]


def base5(value):
    digits = ""
    for _ in range(3):
        value, remainder = divmod(value, 5)
        digits = str(remainder) + digits
    assert value == 0
    return digits


PULL = {width: pull_tables(width) for width in LEADS}
SCATTER = {width: [scatter_tables(width, rotation) for rotation in range(11)] for width in LEADS}


def illegal_costs(ranks):
    width = len(ranks)
    digits = [DIGITS[value] for value in ranks]
    strings = [base5(value) for value in ranks]
    costs = []
    for i, (rotation, roles) in enumerate(LEVELS):
        bad = []
        for j, (u, v, w) in enumerate(PULL[width][i]):
            a, b, c = digits[u][0], digits[v][1], digits[w][2]
            if a == 4 or (a == 3 and 5 * b + c >= 8):
                bad.append(j)
        independent = scatter(strings, roles, SCATTER[width][rotation])
        assert bad == [k for k, value in enumerate(independent) if value > 82]
        costs.append(len(bad))
    whole = scatter(strings, WHOLE, SCATTER[width][0])
    assert sorted(whole) == sorted(ranks)
    return tuple(costs)


def blocking(start, stop, lead):
    first_cut = min(start + lead, stop)
    cuts = [start, *range(first_cut, stop, 11), stop]
    return list(zip(cuts, cuts[1:]))


def row_boundaries(geometry, first):
    boundaries = [first]
    for raw in range(first + 1, len(geometry.metadata)):
        if geometry.metadata[raw][0] != geometry.metadata[raw - 1][0]:
            boundaries.append(raw)
    return boundaries + [len(geometry.cells)]


def planted():
    rng = random.Random(controls.MASTER_SEED + 102)
    results = []
    for i, (roles, retain) in enumerate(product(permutations((0, 1, -1)), (True, False))):
        rotation = i % 10 + 1
        level = LEVELS.index((rotation, roles))
        first = 1 if retain else 2
        geometry = replay.synthetic_geometry((29 + first, 25 + i % 3, 43, 19))
        boundaries = row_boundaries(geometry, first)
        segments = [(boundaries[0], boundaries[2]), (boundaries[2], boundaries[-1])]
        leads = (2 + i % 9, 2 + (3 * i + 1) % 9)
        ranks = [50] if retain else [50, 66]
        restored = list(ranks)
        wrong_rotation_failures = 0
        attempts = 0
        plan = [interval for (start, stop), lead in zip(segments, leads) for interval in blocking(start, stop, lead)]
        for start, stop in plan:
            width = stop - start
            table = SCATTER[width][rotation]
            for attempt in range(1, 10001):
                cipher = [rng.randrange(83) for _ in range(width)]
                if start == first and retain:
                    cipher[0] = 66
                if any(a == b for a, b in zip([ranks[-1], *cipher], cipher)):
                    continue
                plain = scatter([base5(value) for value in cipher], roles, table)
                if max(plain) <= 82:
                    break
            else:
                raise RuntimeError(f"Synthetic block generation capped for plant {i}, block {start}")
            attempts += attempt
            ranks.extend(cipher)
            restored.extend(scatter([base5(value) for value in plain], tuple(-role for role in roles), table))
            costs = illegal_costs(cipher)
            assert costs[level] == 0
            wrong_rotation_failures += costs[LEVELS.index((0, roles))]
        assert ranks[1] == 66 and geometry.lay_out(ranks) == geometry.lay_out(restored)
        results.append({"roles": roles, "retain": retain, "rotation": rotation, "leads": leads,
                        "body_ranks": len(ranks) - 1, "blocks": len(plan), "generation_attempts": attempts,
                        "wrong_unrotated_invalid": wrong_rotation_failures})
    return results


def fault_controls():
    results = []
    for roles in permutations((0, 1, -1)):
        level = LEVELS.index((0, roles))
        out, first, second = next((out, a, b) for out, (a, b, _) in enumerate(PULL[11][level]) if a != b)
        values = [0] * 11
        values[first] = 75
        assert illegal_costs(values)[level] == 0
        values[second] = 10
        assert max(values) <= 82 and illegal_costs(values)[level] == 1
        corrupted = scatter([base5(value) for value in values], roles, SCATTER[11][0])
        assert corrupted[out] == 85
        results.append({"roles": roles, "output_index": out, "source_indices": [first, second], "rank": 85})
    return results


def sum_costs(windows):
    by_level = tuple(map(sum, zip(*windows)))
    free = sum(min(cost) for cost in windows)
    return by_level + (free,)


def min_columns(vectors):
    return tuple(map(min, zip(*vectors)))


def partition_costs(vertices, segment):
    dp = {vertices[0]: (0,) * (len(LEVELS) + 1)}
    for i, stop in enumerate(vertices[1:], 1):
        dp[stop] = min_columns([tuple(map(sum, zip(dp[start], segment[start, stop]))) for start in vertices[:i]])
    return dp[vertices[-1]]


def replay_partition(vertices, segment_costs):
    # Exhaust boundary subsets. Initial lengths are independently selectable
    # on disjoint segments, so no lead can compensate for another segment.
    candidates = []
    interior = vertices[1:-1]
    for mask in range(1 << len(interior)):
        chosen = [vertices[0], *(v for i, v in enumerate(interior) if mask & (1 << i)), vertices[-1]]
        incoming = [segment_costs[a, b] for a, b in zip(chosen, chosen[1:])]
        candidates.append(tuple(sum(cost[k] for cost in incoming) for k in range(len(LEVELS) + 1)))
    return min_columns(candidates), len(candidates)


def inspect_panel(values, geometry, check_time):
    cached_blocks = {}
    result = {}
    for retain in (True, False):
        boundaries = row_boundaries(geometry, 1 if retain else 2)
        per_lead = {h: {} for h in LEADS}
        per_segment = {}
        for i, start in enumerate(boundaries[:-1]):
            for stop in boundaries[i + 1:]:
                check_time()
                for lead in LEADS:
                    windows = []
                    for block in blocking(start, stop, lead):
                        if block not in cached_blocks:
                            a, b = block
                            cached_blocks[block] = illegal_costs(values[a:b])
                        windows.append(cached_blocks[block])
                    per_lead[lead][start, stop] = sum_costs(windows)
                per_segment[start, stop] = min_columns([per_lead[h][start, stop] for h in LEADS])
        exact = partition_costs(boundaries, per_segment)
        other, mask_count = replay_partition(boundaries, per_segment)
        assert exact == other
        contiguous = [per_lead[h][boundaries[0], boundaries[-1]][:-1] for h in LEADS]
        all_native = [tuple(map(sum, zip(*(per_lead[h][a, b][:-1] for a, b in zip(boundaries, boundaries[1:])))))
                      for h in LEADS]
        result[retain] = {"boundaries_raw": boundaries, "reset_subsets_checked": mask_count,
                          "continuous": contiguous, "native": all_native, "partition_minima": exact[:-1],
                          "partition_minimum_with_roles_free_per_block": exact[-1]}
    return result, len(cached_blocks)


def apply_primary_crosscheck(panels, prior):
    for setting in PRIMARY:
        roles = (0, 1, -1) if setting.rule == "forward" else (0, -1, 1)
        idx = LEVELS.index((0, roles))
        for name in NAMES:
            expected = prior["eye"][setting.label]["bodies"][name]["invalid"]
            assert panels[name][setting.retain][setting.policy][10][idx] == expected


def summarize(panels):
    global_counts = []
    for policy, retain in FRAMINGS:
        arrays = [panels[name][retain][policy] for name in NAMES]
        sums = [[sum(item[h][i] for item in arrays) for i in range(len(LEVELS))] for h in range(len(LEADS))]
        global_counts.append({"policy": policy, "retain": retain, "invalid_counts_by_lead_then_level": sums,
                              "min_invalid": min(map(min, sums)), "max_invalid": max(map(max, sums)),
                              "legal_settings": sum(v == 0 for row in sums for v in row)})
    assert len(global_counts) * len(LEADS) * len(LEVELS) == 2904
    minima = {}
    for name in NAMES:
        variants = panels[name]
        constant = min(min(frame["partition_minima"]) for frame in variants.values())
        per_block = min(frame["partition_minimum_with_roles_free_per_block"] for frame in variants.values())
        assert per_block <= constant
        minima[name] = {"roles_constant_per_panel": constant, "roles_free_per_block": per_block}
    return global_counts, minima


def run(controls_only):
    begin_utc = utc_now()
    begin = time.perf_counter()

    def check_time():
        if time.perf_counter() - begin > CAP_SECONDS:
            raise TimeoutError("W321 range follow-up exceeded fixed cap")

    plants = planted()
    faults = fault_controls()
    if controls_only:
        print(f"{len(plants)} planted range checks and {len(faults)} routing faults passed")
        return
    eyes, reference = load_eye()
    counts = {}
    windows = {}
    for name in NAMES:
        counts[name], windows[name] = inspect_panel(eyes[name], reference[name][0], check_time)
    prior = json.loads((RESULTS / "trial.json").read_text(encoding="utf-8"))
    apply_primary_crosscheck(counts, prior)
    global_counts, minima = summarize(counts)
    receipt = {"start_utc": begin_utc, "end_utc": utc_now(), "wall_seconds": time.perf_counter() - begin,
               "leads": list(LEADS), "levels_rotation_and_roles": LEVELS, "whole_glyph_role": WHOLE,
               "plants": plants, "injected_faults": faults, "unique_windows_by_panel": windows,
               "global": global_counts, "panels": counts, "panel_minima_independent_66": minima}
    write_json(RESULTS / "range_check.json", receipt)
    print(f"{begin_utc} to {receipt['end_utc']}, {receipt['wall_seconds']:.2f}s")
    print(f"{sum(windows.values())} distinct windows across the nine bodies, each with {len(LEVELS)} role settings")
    for frame in global_counts:
        print(frame["policy"], frame["retain"], frame["min_invalid"], frame["max_invalid"], frame["legal_settings"])
    print(minima)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    run(parser.parse_args().controls_only)
