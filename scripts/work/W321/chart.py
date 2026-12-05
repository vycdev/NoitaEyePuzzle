"""W321 follow-up: certify minimum shared support across supplied routes."""

import argparse
import json
import random
import time
from itertools import product
from functools import reduce
from operator import or_

import controls
import replay
from routing import NAMES, PRIMARY, sources, transform
from trial import RESULTS, load_eye, prepare, sha, utc_now, write_json

CAP_SECONDS = 300


def as_mask(values):
    return reduce(or_, (1 << value for value in values), 0)


def card(mask):
    return bin(mask).count("1")


def minimize(supports, check_time):
    masks = [[as_mask(values) for values in options] for options in supports]
    frontier = {0: ()}
    frontier_sizes = []
    for options in masks:
        check_time()
        expanded = {}
        for existing, choice in frontier.items():
            for i, current in enumerate(options):
                expanded.setdefault(existing | current, choice + (i,))
        # If A is already contained in B, all possible future completions
        # of A stay contained in the corresponding completions of B.
        frontier = {}
        for combined in sorted(expanded, key=card):
            if not any(previous & combined == previous for previous in frontier):
                frontier[combined] = expanded[combined]
        frontier_sizes.append(len(frontier))
    best = min(frontier, key=card)
    return card(best), frontier[best], frontier_sizes


def reject_smaller(supports, optimum, check_time):
    universe = frozenset().union(*(value_set for body in supports for value_set in body))
    omitted = [[universe.difference(value_set) for value_set in body] for body in reversed(supports)]
    wanted = len(universe) - optimum + 1
    nodes = 0
    failed = set()

    def find(index, possible):
        nonlocal nodes
        nodes += 1
        if nodes % 2048 == 1:
            check_time()
        if len(possible) < wanted:
            return False
        if index == len(omitted):
            return True
        state = (index, possible)
        if state in failed:
            return False
        if any(find(index + 1, possible & missing) for missing in omitted[index]):
            return True
        failed.add(state)
        return False

    assert not find(0, universe), (optimum, wanted)
    return nodes


def certify(supports, check_time):
    size, choices, frontier_sizes = minimize(supports, check_time)
    union = frozenset().union(*(options[i] for options, i in zip(supports, choices)))
    assert len(union) == size
    nodes = reject_smaller(supports, size, check_time)
    return {"minimum_size": size, "choice_indices": choices, "union": sorted(union),
            "dominance_frontier_sizes": frontier_sizes, "independent_nodes": nodes}


def tiny(check_time):
    rng = random.Random(controls.MASTER_SEED + 100)
    small = 0
    for _ in range(200):
        supports = [[frozenset(rng.sample(range(12), rng.randrange(1, 10)))
                     for _ in range(rng.randrange(2, 5))] for _ in range(rng.randrange(2, 6))]
        expected = min(len(frozenset().union(*options)) for options in product(*supports))
        assert certify(supports, check_time)["minimum_size"] == expected
        small += expected <= 6
    return {"cases": 200, "size_at_most_six": small, "size_over_six": 200 - small}


def packet_supports(packet, physical, plans):
    supports = []
    for name in NAMES:
        variants = []
        for setting in PRIMARY:
            route, scatter, _ = plans[setting][name]
            forward = transform(packet[name], route)[setting.start:]
            independent = scatter.decode(physical[name])[setting.start:]
            assert forward == independent
            variants.append(frozenset(forward))
        supports.append(variants)
    return supports


def planted(check_time):
    rng = random.Random(controls.MASTER_SEED + 101)
    supplied_options = [s for s in PRIMARY if not s.retain]
    results = []
    for repeat in range(4):
        packet = {}
        references = {}
        chart = rng.sample(range(75), 53)
        for i, name in enumerate(NAMES):
            setting = supplied_options[(i + repeat) % len(supplied_options)]
            geometry = replay.synthetic_geometry((29 + i, 26 + i, 43 + i))
            scatter = replay.Scatter(geometry, setting.policy == "native", True, setting.rule)
            decoded = [50, 66] + rng.choices(chart, k=len(geometry.cells) - 2)
            physical = scatter.encode_ranks(decoded)
            ciphertext = geometry.extract(physical)
            assert max(ciphertext[1:]) < 83
            row_pairs = [pair for pair, _ in geometry.metadata]
            assert transform(ciphertext, sources(row_pairs, setting)) == decoded
            packet[name] = ciphertext
            references[name] = (geometry, physical, ciphertext)
        physical = {name: reference[1] for name, reference in references.items()}
        certified = certify(packet_supports(packet, physical, prepare(references)), check_time)
        assert certified["minimum_size"] <= 53
        results.append(certified)
    return results


def run(controls_only):
    begin_utc = utc_now()
    begin = time.perf_counter()

    def check_time():
        if time.perf_counter() - begin > CAP_SECONDS:
            raise TimeoutError("W321 chart follow-up exceeded fixed cap")

    tiny_result = tiny(check_time)
    plant_result = planted(check_time)
    if controls_only:
        print(tiny_result, [result["minimum_size"] for result in plant_result])
        return
    original_receipt = json.loads((RESULTS / "trial.json").read_text(encoding="utf-8"))
    eyes, reference = load_eye()
    plans = prepare(reference)
    geometries = {name: ref[0] for name, ref in reference.items()}
    physicals = {name: ref[1] for name, ref in reference.items()}
    eye_supports = packet_supports(eyes, physicals, plans)
    eye_result = certify(eye_supports, check_time)
    eye_result["per_body_supports"] = {name: [sorted(values) for values in variants]
                                      for name, variants in zip(NAMES, eye_supports)}
    eye_result["common_setting_sizes"] = [len(frozenset().union(*columns)) for columns in zip(*eye_supports)]
    groups = controls.lane_groups(geometries)
    nulls = []
    for row in original_receipt["nulls"]:
        check_time()
        family, seed = row["family"], row["seed"]
        if family == "lane":
            packet, _ = controls.lane_packet(eyes, groups, seed)
        else:
            packet, _ = controls.glyph_packet(eyes, seed)
        assert sha(bytes(value for name in NAMES for value in packet[name])) == row["sha256"]
        physical, _ = controls.verify_packet(eyes, packet, geometries, physicals, family)
        supported = packet_supports(packet, physical, plans)
        result = certify(supported, check_time)
        nulls.append({"family": family, "replicate": row["replicate"], "size": result["minimum_size"],
                      "independent_nodes": result["independent_nodes"],
                      "common_setting_sizes": [len(frozenset().union(*vals)) for vals in zip(*supported)]})
    end_utc = utc_now()
    receipt = {"start_utc": begin_utc, "end_utc": end_utc, "wall_seconds": time.perf_counter() - begin,
               "primary_setting_order": [setting.label for setting in PRIMARY], "body_order": NAMES,
               "tiny": tiny_result, "full_size_plants": plant_result, "eyes": eye_result, "nulls": nulls}
    write_json(RESULTS / "chart.json", receipt)
    print(f"{begin_utc} to {end_utc}: {receipt['wall_seconds']:.2f}s")
    print("Common-route Eye supports:", eye_result["common_setting_sizes"])
    print("Free body choices:", eye_result["minimum_size"])
    for family in ("lane", "glyph"):
        sizes = [item["size"] for item in nulls if item["family"] == family]
        print(family, len(sizes), min(sizes), max(sizes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    run(parser.parse_args().controls_only)
