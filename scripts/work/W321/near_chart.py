"""W321 follow-up: graph reachability for charts up to two replacements away."""

import argparse
import json
import random
import time
from collections import Counter
from functools import lru_cache
from itertools import combinations

import controls
from chart import as_mask, card
from joint import block_masks
from range_check import LEADS, LEVELS, blocking, row_boundaries
from routing import NAMES
from trial import RESULTS, load_eye, sha, utc_now, write_json

CAP_SECONDS = 1200
DISTANCES = (0, 1, 2)


class ChartMenu:
    def __init__(self, base_size, ceiling):
        self.base = (1 << base_size) - 1
        self.adds = [tuple(as_mask(s) for s in combinations(range(base_size, ceiling), distance))
                     for distance in DISTANCES]
        self.drops = [tuple(as_mask(s) for s in combinations(range(base_size), distance))
                      for distance in DISTANCES]
        self.drop_all = tuple((1 << len(values)) - 1 for values in self.drops)
        self.outside_cases = tuple(add for values in self.adds for add in values)
        self.outside_allow = {}
        for i, mask in enumerate(self.outside_cases):
            part = mask
            while True:
                self.outside_allow[part] = self.outside_allow.get(part, 0) | (1 << i)
                if not part:
                    break
                part = (part - 1) & mask
        self.exclude_rank = self.drop_tables(base_size)
        self.drop_filter = lru_cache(maxsize=16384)(self.allow_drops)

    def drop_tables(self, base_size):
        banks = []
        for distance in DISTANCES:
            rank_tables = [self.drop_all[distance]] * base_size
            for i, mask in enumerate(self.drops[distance]):
                while mask:
                    bit = mask & -mask
                    rank = bit.bit_length() - 1
                    rank_tables[rank] ^= 1 << i
                    mask ^= bit
            by_byte = []
            for start in range(0, base_size, 8):
                byte_matches = [self.drop_all[distance]]
                for byte in range(1, 256):
                    bit = byte & -byte
                    rank = start + bit.bit_length() - 1
                    earlier = byte_matches[byte ^ bit]
                    byte_matches.append(earlier & rank_tables[rank] if rank < base_size else earlier)
                by_byte.append(byte_matches)
            banks.append(by_byte)
        return banks

    def allow_drops(self, inside, distance):
        result = self.drop_all[distance]
        for table in self.exclude_rank[distance]:
            result &= table[inside & 255]
            inside >>= 8
        assert inside == 0
        return result

    def relaxed(self, support):
        return self.outside_allow.get(support & ~self.base, 0)

    def allowed(self, support, outer, distance):
        if support & ~(self.base | outer):
            return 0
        return self.drop_filter(support & self.base, distance)


def chart_graphs(values, geometry, verify, check_time):
    cached_blocks = {}
    indicators = []
    for first in (1, 2):
        boundaries = row_boundaries(geometry, first)
        vertices = len(boundaries)
        by_level = [[[] for _ in boundaries] for _ in LEVELS]
        for start in range(vertices - 1):
            for stop in range(start + 1, vertices):
                check_time()
                start_index, stop_index = boundaries[start], boundaries[stop]
                by_lead = []
                for h in LEADS:
                    required = [0] * len(LEVELS)
                    for block in blocking(start_index, stop_index, h):
                        if block not in cached_blocks:
                            a, b = block
                            cached_blocks[block] = block_masks(values[a:b], verify)
                        for k, support in enumerate(cached_blocks[block]):
                            required[k] |= support
                    by_lead.append(required)
                for k, masks in enumerate(zip(*by_lead)):
                    by_level[k][stop].append((start, tuple(dict.fromkeys(masks))))
        indicators.append(by_level)
    return list(zip(*indicators)), len(cached_blocks)


def forward(graph, viable, bits_for):
    reachable = [viable]
    for edges in graph[1:]:
        available = 0
        for start, variants in edges:
            before = reachable[start] & ~available
            if before:
                available |= before & or_masks(variants, bits_for)
        reachable.append(available)
    return reachable[-1]


def backward(graph, viable, bits_for):
    # Start at the terminal vertex and propagate charts along reversed edges.
    remaining = [0] * len(graph)
    remaining[-1] = viable
    for end in range(len(graph) - 1, 0, -1):
        if remaining[end]:
            for start, variants in graph[end]:
                remaining[start] |= remaining[end] & or_masks(variants, bits_for)
    return remaining[0]


def or_masks(variants, bits_for):
    allowed = 0
    for support in variants:
        allowed |= bits_for(support)
    return allowed


def all_panels(graphs, candidates, bits_for, walk):
    for panel in graphs:
        accepts = 0
        for indicator in panel:
            candidates_left = candidates & ~accepts
            if candidates_left:
                accepts |= walk(indicator, candidates_left, bits_for)
        candidates &= accepts
        if not candidates:
            break
    return candidates


def literal_paths(graph, chart):
    incoming = [False] * len(graph)
    incoming[0] = True
    for j in range(1, len(graph)):
        incoming[j] = any(incoming[i] and any(mask & chart == mask for mask in variants)
                          for i, variants in graph[j])
    return incoming[-1]


def direct_menu(graphs, menu, check_time):
    maybe = all_panels(graphs, menu.outside_allow[0], menu.relaxed, forward)
    reference = all_panels(reversed(graphs), menu.outside_allow[0], menu.relaxed, backward)
    assert maybe == reference
    answer = {}
    while maybe:
        check_time()
        bit = maybe & -maybe
        outer = menu.outside_cases[bit.bit_length() - 1]
        maybe ^= bit
        distance = card(outer)

        def allowed(support):
            return menu.allowed(support, outer, distance)

        candidates = menu.drop_all[distance]
        kept = all_panels(graphs, candidates, allowed, forward)
        reference = all_panels(reversed(graphs), candidates, allowed, backward)
        assert reference == kept
        if kept:
            answer[outer] = kept
            # A concrete chart also satisfies direct edge membership in each panel.
            one = kept & -kept
            chart = (menu.base ^ menu.drops[distance][one.bit_length() - 1]) | outer
            assert all(any(literal_paths(graph, chart) for graph in panel) for panel in graphs)
    return answer


def tiny(check_time):
    rng = random.Random(controls.MASTER_SEED + 105)
    menu = ChartMenu(6, 9)
    good = 0
    for _ in range(200):
        panels = []
        for _ in range(rng.randrange(2, 5)):
            graphs = []
            for _ in range(2):
                nodes = rng.randrange(2, 6)
                graph = [[] for _ in range(nodes)]
                for j in range(1, nodes):
                    for i in range(j):
                        if i + 1 < j and rng.randrange(2):
                            continue
                        variants = [as_mask(rng.sample(range(9), rng.randrange(2, 8)))
                                    for _ in range(rng.randrange(1, 4))]
                        graph[j].append((i, variants))
                graphs.append(graph)
            panels.append(graphs)
        expected = {}
        for distance in DISTANCES:
            for outer in menu.adds[distance]:
                for i, removed in enumerate(menu.drops[distance]):
                    chart = (menu.base ^ removed) | outer
                    if all(any(literal_paths(graph, chart) for graph in panel) for panel in panels):
                        expected[outer] = expected.get(outer, 0) | (1 << i)
        assert direct_menu(panels, menu, check_time) == expected
        good += bool(expected)
    count = sum(len(a) * len(d) for a, d in zip(menu.adds, menu.drops))
    return {"positive": good, "negative": 200 - good, "charts_per_case": count}


def packet_summary(values, reference, menu, verify, check_time):
    all_options = []
    windows = 0
    for name in NAMES:
        graphs, count = chart_graphs(values[name], reference[name][0], verify, check_time)
        all_options.append(graphs)
        windows += count
    charts_by_group = []
    union = {}
    for graphs in zip(*all_options):
        selected = direct_menu(graphs, menu, check_time)
        counts = [0, 0, 0]
        for outer, acceptable in selected.items():
            counts[card(outer)] += card(acceptable)
            union[outer] = union.get(outer, 0) | acceptable
        charts_by_group.append(counts)
    chart_counts = [0, 0, 0]
    for outer, viable in union.items():
        chart_counts[card(outer)] += card(viable)
    return {"chart_count_by_distance": chart_counts, "chart_counts_by_group": charts_by_group,
            "independently_replayed_block_routes": windows * len(LEVELS) if verify else 0}


def run(controls_only):
    started = utc_now()
    begin = time.perf_counter()

    def check_time():
        if time.perf_counter() - begin > CAP_SECONDS:
            raise TimeoutError("W321 near-chart follow-up exceeded fixed cap")

    small = tiny(check_time)
    if controls_only:
        print(small)
        return
    menu = ChartMenu(83, 100)
    count = sum(len(a) * len(d) for a, d in zip(menu.adds, menu.drops))
    assert count == 464220
    receipt = {"start_utc": started, "rotation_and_role_order": LEVELS, "distances": DISTANCES,
               "charts_per_group": count, "tiny_controls": small, "nulls": []}
    try:
        eyes, reference = load_eye()
        geometries = {name: ref[0] for name, ref in reference.items()}
        physical = {name: ref[1] for name, ref in reference.items()}
        groups = controls.lane_groups(geometries)
        receipt["eyes"] = packet_summary(eyes, reference, menu, True, check_time)
        assert receipt["eyes"]["chart_count_by_distance"][0] == 0
        print("Eye distinct charts of distances 0, 1, 2:", receipt["eyes"]["chart_count_by_distance"], flush=True)
        if any(receipt["eyes"]["chart_count_by_distance"]):
            print("A legal chart path passed independent range replay.", flush=True)
        trial_data = json.loads((RESULTS / "trial.json").read_text(encoding="utf-8"))
        for row in trial_data["nulls"]:
            family, seed = row["family"], row["seed"]
            if family == "lane":
                packet, _ = controls.lane_packet(eyes, groups, seed)
            else:
                packet, _ = controls.glyph_packet(eyes, seed)
            assert sha(bytes(value for name in NAMES for value in packet[name])) == row["sha256"]
            controls.verify_packet(eyes, packet, geometries, physical, family)
            summary = packet_summary(packet, reference, menu, True, check_time)
            del summary["chart_counts_by_group"]
            receipt["nulls"].append({"family": family, "replicate": row["replicate"], **summary})
            if row["replicate"] % 10 == 0:
                print(f"Replayed {row['replicate']} {family} controls", flush=True)
    except TimeoutError as error:
        receipt["cap"] = str(error)
    receipt["end_utc"] = utc_now()
    receipt["wall_seconds"] = time.perf_counter() - begin
    write_json(RESULTS / "near_chart.json", receipt)
    print(f"{started} to {receipt['end_utc']}, {receipt['wall_seconds']:.2f}s")
    for family in ("lane", "glyph"):
        found = [tuple(item["chart_count_by_distance"]) for item in receipt["nulls"] if item["family"] == family]
        print(family, len(found), Counter(next((i for i, n in enumerate(row) if n), None) for row in found))
    if "cap" in receipt:
        print(receipt["cap"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    run(parser.parse_args().controls_only)
