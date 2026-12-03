"""A nine-body rank-repertoire certificate without using resolved phases."""

from collections import Counter
from functools import lru_cache
import itertools
from random import Random
from time import perf_counter, process_time

import physical
from run import (
    ALPHABET, DRIVERS, RESULT, euler_draw, json_bytes, known_packets, load_corpus, now, settings,
)


CAPS = (41, 52, 60)
STATE_CAP = 500_000


class TimeCap(Exception):
    pass


def count_ranks(mask):
    return bin(mask).count("1")


def most_frequent(driver):
    counts = Counter(driver)
    return max(driver, key=counts.__getitem__)


def phase_options(packet, driver, letter):
    width = len(driver)
    rows = []
    for body in packet:
        options = set()
        for phase in range(width):
            selected = {
                rank for position, rank in enumerate(body)
                if driver[(position + phase) % width] == letter
            }
            options.add(sum(1 << rank for rank in selected))
        rows.append(tuple(sorted(options)))
    return tuple(rows)


def residue_options(packet, driver, letter):
    width = len(driver)
    offsets = {i for i, char in enumerate(driver) if char == letter}
    result = []
    for body in packet:
        residue_classes = [set(body[start::width]) for start in range(width)]
        unions = {
            sum(1 << rank for rank in set.union(*(residue_classes[(i - phase) % width]
                                                 for i in offsets)))
            for phase in range(width)
        }
        result.append(tuple(sorted(unions)))
    return tuple(result)


def depth_first(groups, cap, seconds):
    start = process_time()
    groups = sorted(groups, key=lambda group: -min(map(count_ranks, group)))
    states = 0

    @lru_cache(maxsize=STATE_CAP)
    def visit(depth, used):
        nonlocal states
        states += 1
        if states % 1024 == 0 and process_time() - start > seconds:
            raise TimeCap
        if depth == len(groups):
            return True
        options = sorted({used | additions for additions in groups[depth]}, key=count_ranks)
        for option in options:
            if count_ranks(option) > cap:
                break
            if visit(depth + 1, option):
                return True
        return False

    try:
        status = "compatible" if visit(0, 0) else "impossible"
    except TimeCap:
        status = "time_cap"
    return {"status": status, "unique_states_and_revisits_after_eviction": states,
            "cpu_seconds": process_time() - start}


def breadth_first(groups, cap, seconds):
    start = process_time()
    frontier = {0}
    peak = 1
    pairs = 0
    status = "compatible"
    for index, group in enumerate(reversed(groups)):
        last_body = index + 1 == len(groups)
        current = set()
        for prior in frontier:
            for additions in group:
                pairs += 1
                if pairs % 8192 == 0 and process_time() - start > seconds:
                    status = "time_cap"
                    break
                combined = prior | additions
                if count_ranks(combined) <= cap:
                    if last_body:
                        return {"status": "compatible", "peak_frontier": peak,
                                "pairs_checked": pairs, "cpu_seconds": process_time() - start}
                    current.add(combined)
                    if len(current) == STATE_CAP:
                        status = "frontier_cap"
                        break
            if status != "compatible":
                break
        peak = max(peak, len(current))
        if status != "compatible":
            break
        if not current:
            status = "impossible"
            break
        frontier = current
    return {"status": status, "peak_frontier": peak, "pairs_checked": pairs,
            "cpu_seconds": process_time() - start}


def brute_force(groups, cap):
    for combination in itertools.product(*groups):
        combined = 0
        for mask in combination:
            combined |= mask
        if count_ranks(combined) <= cap:
            return "compatible"
    return "impossible"


def self_check():
    counts = Counter()
    for i in range(100):
        rng = Random(126950 + i)
        groups = [tuple({rng.randrange(64) for _ in range(rng.randrange(1, 6))})
                  for _ in range(rng.randrange(2, 6))]
        for cap in range(1, 7):
            expected = brute_force(groups, cap)
            assert depth_first(groups, cap, 30)["status"] == expected
            assert breadth_first(groups, cap, 30)["status"] == expected
            counts[expected] += 1
    return counts


def measure(packet, driver, caps, budget):
    focus = most_frequent(driver)
    groups = phase_options(packet, driver, focus)
    independent = residue_options(packet, driver, focus)
    assert groups == independent
    results = {}
    for cap in caps:
        depth = depth_first(groups, cap, budget)
        breadth = breadth_first(independent, cap, budget)
        outcomes = {depth["status"], breadth["status"]}
        if outcomes <= {"compatible", "impossible"}:
            assert len(outcomes) == 1
            finding = depth["status"]
        else:
            finding = "unknown"
        results[cap] = {"depth_first": depth, "breadth_first": breadth, "both": finding}
    return {
        "letter": focus,
        "distinct_options_by_body": list(map(len, groups)),
        "results_by_cap": results,
    }


def main():
    start, wall, cpu = now(), perf_counter(), process_time()
    finite_checks = self_check()
    menu = tuple(settings())
    info, texts = known_packets(menu)
    plants = []
    for i, (plant, text) in enumerate(zip(info, texts)):
        setting = menu[i % len(menu)]
        packet = physical.encode(text, ALPHABET, setting.driver, setting.chart)
        cap = plant["plaintext_ranks_used"]
        known = measure(packet, setting.driver, (cap,), 30)
        routes = known["results_by_cap"][cap]
        assert all(routes[way]["status"] != "impossible" for way in ("depth_first", "breadth_first"))
        plants.append({"seed": plant["seed"], "known_repertoire": cap, "driver": setting.driver, **known})

    _, cipher = load_corpus()
    result = {
        "start_utc": start, "tiny_checks": finite_checks, "known_text": plants,
        "eye": {driver: measure(cipher, driver, CAPS, 90) for driver in DRIVERS},
    }
    nulls = []
    for i in range(2):
        seed = 126200 + i
        rng = Random(seed)
        draw = tuple(bytes(euler_draw(body, rng)) for body in cipher)
        assert all(physical.same_trail(a, b) for a, b in zip(cipher, draw))
        nulls.append({"seed": seed, "drivers": {driver: measure(draw, driver, CAPS, 30) for driver in DRIVERS}})
    result["exact_bigram_nulls"] = nulls
    result["end_utc"] = now()
    result["wall_seconds"] = perf_counter() - wall
    result["cpu_seconds"] = process_time() - cpu
    (RESULT / "union_support.json").write_bytes(json_bytes(result))


if __name__ == "__main__":
    main()
