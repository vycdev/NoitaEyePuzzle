"""Audit transfer when the order of the physical triangles tags each block."""

import itertools
import json
import random
import time
from collections import Counter

from plants import CASES, build_packets
from replay import ORDER, blocks, catalogue, physical_points, reconstruct, score, utc, valid_directions
from screen import OUT, Row, write_json


def order_tags(native, sites):
    table = {p: {i: direction for i, _, direction in native[p]} for p in ORDER}
    return {
        p: [
            (tuple(table[p][i] for i in (head, head + 1)), tuple(table[p][i] for i in (tail, tail + 1)))
            for _, head, tail in sites[p]
        ]
        for p in ORDER
    }


def audit(flat, sites, tags, seed, same_order=False, exact=False):
    variants = {}
    literal = {}
    for panel in ORDER:
        orders = tags[panel]
        values = blocks(flat[panel], sites[panel])
        literal[panel] = tuple(((a_kind, a), (b_kind, b)) for (a_kind, b_kind), (a, b) in zip(orders, values))
        options = []
        for mask, groups in valid_directions(flat[panel], sites[panel]):
            tagged = []
            allowed = True
            for i, ((a, b), (a_kind, b_kind)) in enumerate(zip(groups, orders)):
                swap = (mask >> i) & 1
                if swap:
                    a_kind, b_kind = b_kind, a_kind
                    if same_order and a_kind != b_kind:
                        allowed = False
                        break
                tagged.append(((a_kind, a), (b_kind, b)))
            if allowed:
                options.append((mask, tuple(tagged)))
        assert options[0] == (0, literal[panel])
        variants[panel] = options
    observed = score(literal)
    rng = random.Random(seed)
    hist = Counter()
    for _ in range(399):
        draw = {p: rng.choice(variants[p])[1] for p in ORDER}
        hist[score(draw)["D"]] += 1
    sizes = [len(sites[p]) for p in ("W2", "W3", "W4", "E5")]
    tail = 1 + sum(n for d, n in hist.items() if d >= observed["D"])
    result = {
        "seed": seed, "observed": observed, "sample_p_numerator": tail,
        "sample_p_denominator": 400, "null_D": dict(hist),
        "legal_row_direction_counts": {p: len(variants[p]) for p in ORDER},
        "call": sum(sizes) >= 12 and sum(n > 0 for n in sizes) >= 3
        and observed["T"] >= 3 and observed["D"] > 0 and tail <= 20,
    }
    if exact:
        counts = Counter()
        for selected in itertools.product(*variants.values()):
            counts[score({p: value[1] for p, value in zip(ORDER, selected)})["D"]] += 1
        result["exact_null_D"] = dict(counts)
    return result


def main():
    start, tick = utc(), time.perf_counter()
    eye, native, _ = reconstruct()
    ranges = catalogue()
    site_profiles, mask_profiles, shape = {}, {}, {}
    for p in ORDER:
        shape[p] = []
        for row, pieces in itertools.groupby(native[p], key=lambda record: record[1]):
            positions = [pos for pos, _, _ in pieces]
            shape[p].append(Row(p, row, positions[0], (0,) * len(positions)))
    for profile in ("wide", "masked"):
        active = profile == "masked"
        site_profiles[profile], _ = physical_points(native, ranges, opening=active, atlas=active)
        mask_profiles[profile] = {
            p: ({pos for pos in range(len(eye[p])) if pos < 24 or any(a <= pos < b for a, b in ranges[p])}
                if active else set())
            for p in ORDER
        }
    tags = order_tags(native, site_profiles["masked"])
    base = json.loads((OUT / "eye.json").read_text())["eligible_endpoints"]
    for p in ORDER:
        assert site_profiles["masked"][p] == [(item["row"], item["head_cell"], item["tail_cell"]) for item in base[p]]
    observed = {}
    for name in ("carried", "site_matched"):
        observed[name] = audit(
            eye, site_profiles["masked"], tags, f"W309|tag-{name}|eye", name == "site_matched", exact=True,
        )
    controls = {}
    for profile in ("wide", "masked"):
        counts = Counter()
        profiles = {name: [] for name in ("carried", "site_matched")}
        sites = site_profiles[profile]
        tag_book = order_tags(native, sites)
        for case in range(CASES):
            positive, negative, _ = build_packets(shape, mask_profiles[profile], f"W309|plant-{profile}|{case}")
            for arm, packet in (("positive", positive), ("negative", negative)):
                values = {p: tuple(x for row in packet[p] for x in row.cells) for p in ORDER}
                for name in ("carried", "site_matched"):
                    fit = audit(values, sites, tag_book, f"W309|tag-{profile}-{arm}-{name}|{case}", name == "site_matched")
                    counts[f"{name}_{arm}"] += fit["call"]
                    profiles[name].append({
                        "case": case, "arm": arm, "call": fit["call"],
                        "D": fit["observed"]["D"], "T": fit["observed"]["T"],
                        "tail_numerator": fit["sample_p_numerator"],
                    })
        controls[profile] = {"calls": dict(counts), "arms": profiles}
    result = {
        "start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - tick,
        "eye_groups_by_triangle_order": {p: [order for order in tags[p]] for p in ORDER},
        "eye": observed, "controls": controls,
    }
    write_json("orientation.json", result)
    print({name: d["exact_null_D"] for name, d in observed.items()}, {p: d["calls"] for p, d in controls.items()})


if __name__ == "__main__":
    main()
