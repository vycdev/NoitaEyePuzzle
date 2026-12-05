"""W321 follow-up: combine shared-chart and framing relaxations."""

import argparse
import json
import random
import time
from collections import Counter
from itertools import combinations, product

import controls
import replay
from chart import as_mask, card
from range_check import LEADS, LEVELS, PULL, SCATTER, base5, blocking, row_boundaries, scatter
from routing import DIGITS, FRAMINGS, NAMES
from trial import RESULTS, load_eye, sha, utc_now, write_json

CAP_SECONDS = 1200
LIMIT = 83
SETTINGS = tuple(product(range(len(FRAMINGS)), range(len(LEADS)), range(len(LEVELS))))
LEVEL_INDICES = tuple(tuple(i for i, (_, _, k) in enumerate(SETTINGS) if k == level) for level in range(len(LEVELS)))


def block_masks(ranks, verify):
    n = len(ranks)
    lead = [25 * DIGITS[v][0] for v in ranks]
    mid = [5 * DIGITS[v][1] for v in ranks]
    end = [DIGITS[v][2] for v in ranks]
    masks = tuple(as_mask(lead[a] + mid[b] + end[c] for a, b, c in route) for route in PULL[n])
    if verify:
        strings = [base5(value) for value in ranks]
        shadow = tuple(as_mask(scatter(strings, roles, SCATTER[n][rotation])) for rotation, roles in LEVELS)
        assert masks == shadow
    return masks


def panel_masks(ranks, geometry, check_time, verify):
    cached = {}
    output = []
    for policy, retain in FRAMINGS:
        check_time()
        vertices = row_boundaries(geometry, 1 if retain else 2)
        if policy == "continuous":
            vertices = [vertices[0], vertices[-1]]
        for lead in LEADS:
            combined = [0] * len(LEVELS)
            for i, j in zip(vertices, vertices[1:]):
                for block in blocking(i, j, lead):
                    if block not in cached:
                        a, b = block
                        cached[block] = block_masks(ranks[a:b], verify)
                    for k, mask in enumerate(cached[block]):
                        combined[k] |= mask
            output.extend(combined)
    assert len(output) == len(SETTINGS)
    return output, len(cached)


def pooled_arms(panels):
    sizes = [card(as_union(masks)) for masks in zip(*panels)]
    return {"minimum_size": min(sizes), "maximum_size": max(sizes),
            "settings_at_most_83": sum(size <= LIMIT for size in sizes),
            "histogram": dict(sorted(Counter(sizes).items())), "settings": len(sizes)}


def as_union(masks):
    result = 0
    for mask in masks:
        result |= mask
    return result


def within_chart(options, limit, check_time):
    bodies = [tuple(sorted(set(variants), key=card)) for variants in options]
    bodies.sort(key=lambda variants: (-card(variants[0]), len(variants)))
    failed = set()
    visited = 0

    def find(i, accumulated):
        nonlocal visited
        visited += 1
        if visited % 4096 == 1:
            check_time()
        if card(accumulated) > limit:
            return False
        if i == len(bodies):
            return True
        state = (i, accumulated)
        if state in failed:
            return False
        if any(find(i + 1, accumulated | variant) for variant in bodies[i]):
            return True
        failed.add(state)
        return False

    return find(0, 0), visited


def complement_chart(options, limit, check_time):
    universe = as_union(mask for row in options for mask in row)
    goal = card(universe) - limit
    by_body = [list(dict.fromkeys(universe ^ support for support in variants)) for variants in reversed(options)]
    failed = set()
    visited = 0

    def visit(i, missing):
        nonlocal visited
        visited += 1
        if visited % 4096 == 1:
            check_time()
        if card(missing) < goal:
            return False
        if i == len(by_body):
            return True
        state = i, missing
        if state in failed:
            return False
        if any(visit(i + 1, missing & mask) for mask in by_body[i]):
            return True
        failed.add(state)
        return False

    return visit(0, universe), visited


def test_level(options, limit, check_time):
    direct, nodes = within_chart(options, limit, check_time)
    other, independent_nodes = complement_chart(options, limit, check_time)
    assert direct == other
    return {"compatible": direct, "nodes": nodes, "independent_nodes": independent_nodes}


def controls_tiny(check_time):
    rng = random.Random(controls.MASTER_SEED + 103)
    yes = 0
    for _ in range(150):
        options = [[as_mask(rng.sample(range(13), rng.randrange(1, 10))) for _ in range(rng.randrange(2, 5))]
                   for _ in range(rng.randrange(2, 6))]
        limit = rng.randrange(3, 10)
        expected = any(card(as_union(choice)) <= limit for choice in product(*options))
        result = test_level(options, limit, check_time)
        assert result["compatible"] == expected
        yes += expected
    return {"positive": yes, "negative": 150 - yes}


def full_plants(check_time):
    rng = random.Random(controls.MASTER_SEED + 104)
    results = []
    for repeat, level in enumerate((6, 20, 34, 47)):
        rotation, roles = LEVELS[level]
        panels = []
        for i in range(len(NAMES)):
            policy_i = (i + repeat) % 4
            mode, retain = FRAMINGS[policy_i]
            geometry = replay.synthetic_geometry((29 + i, 26 + i, 43 + i))
            boundaries = row_boundaries(geometry, 1 if retain else 2)
            if mode == "continuous":
                boundaries = [boundaries[0], boundaries[-1]]
            lead = 2 + i
            cipher = [50] if retain else [50, 66]
            for a, b in zip(boundaries, boundaries[1:]):
                for start, stop in blocking(a, b, lead):
                    table = SCATTER[stop - start][rotation]
                    for attempt in range(10000):
                        ranks = [rng.randrange(83) for _ in range(stop - start)]
                        if retain and start == 1:
                            ranks[0] = 66
                        plain = scatter([base5(v) for v in ranks], roles, table)
                        if max(plain) <= 82:
                            break
                    else:
                        raise RuntimeError(f"Cannot generate planted chart block {repeat}, {i}, {start}")
                    cipher.extend(ranks)
            masks, _ = panel_masks(cipher, geometry, check_time, True)
            index = SETTINGS.index((policy_i, lead - 1, level))
            chart = (1 << 83) - 1
            assert masks[index] & chart == masks[index]
            panels.append(masks)
        options = [[panel[index] for index in LEVEL_INDICES[level]] for panel in panels]
        result = test_level(options, LIMIT, check_time)
        assert result["compatible"]
        results.append({"rotation": rotation, "roles": roles, "supplied_chart": "0–82",
                        "pooled_global": pooled_arms(panels), "separate_frames": result})
    return results


def common_ranges(data):
    panels = data["panels"]
    by_indicator = {key: [sum(panels[name][key]["partition_minima"][i] for name in NAMES)
                          for i in range(len(LEVELS))] for key in ("true", "false")}
    indicator_free = [sum(min(panels[name][key]["partition_minima"][i] for key in by_indicator)
                          for name in NAMES) for i in range(len(LEVELS))]
    return {"common_roles_and_indicator_ranges": by_indicator,
            "common_roles_indicator_free": indicator_free}


def cover(data):
    panels = data["panels"]
    bad = {}
    for name in NAMES:
        belongs = []
        for fram_i, lead_i, level in SETTINGS:
            policy, retain = FRAMINGS[fram_i]
            frame = panels[name][str(retain).lower()][policy]
            belongs.append(frame[lead_i][level] > 0)
        bad[name] = belongs
    masks = {name: as_mask(i for i, failure in enumerate(bits) if failure) for name, bits in bad.items()}
    universe = (1 << len(SETTINGS)) - 1
    min_witnesses = []
    for size in range(1, len(NAMES) + 1):
        for subset in combinations(NAMES, size):
            hit = as_union(masks[name] for name in subset) == universe
            shadow = all(any(bad[name][i] for name in subset) for i in range(len(SETTINGS)))
            assert hit == shadow
            if hit:
                min_witnesses.append(subset)
        if min_witnesses:
            return {"minimum_panel_count": size, "minimum_panel_subsets": min_witnesses,
                    "fewest_failed_panels_in_one_setting": min(map(sum, zip(*bad.values()))),
                    "legal_by_panel": {name: bits.count(False) for name, bits in bad.items()}}
    raise AssertionError("At least one global setting has no rejection")


def run(controls_only):
    started = utc_now()
    begin = time.perf_counter()

    def check_time():
        if time.perf_counter() - begin > CAP_SECONDS:
            raise TimeoutError("W321 joint follow-up exceeded fixed cap")

    tiny = controls_tiny(check_time)
    planted = full_plants(check_time)
    if controls_only:
        print(tiny, [item["pooled_global"]["minimum_size"] for item in planted])
        return
    receipt = {"start_utc": started, "rotations_and_roles": LEVELS, "lead_widths": list(LEADS), "framings": FRAMINGS,
               "small_controls": tiny, "full_size_plants": planted, "pooled_nulls": [], "body_specific_groups": []}
    range_data = json.loads((RESULTS / "range_check.json").read_text(encoding="utf-8"))
    receipt["local_reset_range"] = common_ranges(range_data)
    receipt["range_cover"] = cover(range_data)
    try:
        eyes, reference = load_eye()
        geometries = {name: reference[name][0] for name in NAMES}
        physical = {name: reference[name][1] for name in NAMES}
        masks = []
        windows = 0
        for name in NAMES:
            selected, count = panel_masks(eyes[name], geometries[name], check_time, True)
            masks.append(selected)
            windows += count
        receipt["independently_replayed_eye_blocks"] = windows * len(LEVELS)
        receipt["pooled_eyes"] = pooled_arms(masks)
        for layer_indices in LEVEL_INDICES:
            options = [[mask_set[index] for index in layer_indices] for mask_set in masks]
            receipt["body_specific_groups"].append(test_level(options, LIMIT, check_time))
        trial_data = json.loads((RESULTS / "trial.json").read_text(encoding="utf-8"))
        groups = controls.lane_groups(geometries)
        for row in trial_data["nulls"]:
            family, seed = row["family"], row["seed"]
            if family == "lane":
                packet, _ = controls.lane_packet(eyes, groups, seed)
            else:
                packet, _ = controls.glyph_packet(eyes, seed)
            assert sha(bytes(value for name in NAMES for value in packet[name])) == row["sha256"]
            controls.verify_packet(eyes, packet, geometries, physical, family)
            packet_masks = [panel_masks(packet[name], geometries[name], check_time, False)[0] for name in NAMES]
            receipt["pooled_nulls"].append({"family": family, "replicate": row["replicate"], **pooled_arms(packet_masks)})
    except TimeoutError as error:
        receipt["cap"] = str(error)
    receipt["end_utc"] = utc_now()
    receipt["wall_seconds"] = time.perf_counter() - begin
    write_json(RESULTS / "joint.json", receipt)
    print(f"{started} to {receipt['end_utc']}, {receipt['wall_seconds']:.2f}s")
    print("pooled", receipt.get("pooled_eyes"))
    print("separate frames", Counter(x["compatible"] for x in receipt["body_specific_groups"]))
    print("range cover", receipt["range_cover"])
    for policy, values in receipt["local_reset_range"].items():
        print(policy, values if isinstance(values, dict) else Counter(values))
    for family in ("lane", "glyph"):
        entries = [item["minimum_size"] for item in receipt["pooled_nulls"] if item["family"] == family]
        if entries:
            print("pooled nulls", family, len(entries), min(entries), max(entries))
    if "cap" in receipt:
        print(receipt["cap"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    run(parser.parse_args().controls_only)
