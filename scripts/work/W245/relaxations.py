"""Test the strongest fringe geometries from the opening-cut audit."""

import json
import time
from collections import Counter
from fractions import Fraction
from math import prod

from attainability import witness_lanes
from exact_null import label_domains, summarize
from followups import compare_menus, protected_positions
from registered_scan import search_registrations
from replay import audit_corpus, audit_geometry
from screen import build_geometry, coordinates, load_atlas, load_csv, score, write_receipt


SETTINGS = ((0, 23, 2), (22, 17, 2), (24, 26, 1))


def main():
    started = time.monotonic()
    values, metadata = load_csv()
    bodies, count = audit_corpus(values, metadata)
    lengths = tuple(map(len, bodies))
    atlas = load_atlas()
    registry = list(atlas)
    menus, replays, lanes = {}, {}, {}
    for cut, minimum_length, repeats in SETTINGS:
        name = f"cut{cut}_length{minimum_length}_repeats{repeats}"
        records, _ = search_registrations(bodies, cut=cut, length_floor=minimum_length, repeat_floor=repeats)
        rows = tuple(core for core, _ in records)
        blocked = atlas + rows
        registry.extend(rows)
        menus[name] = geometry = build_geometry(lengths, blocked, rows)
        replays[name] = audit_geometry(bodies, blocked, rows, geometry)
        _, lanes[name], disjoint = score(set(geometry.flank_cells))
        assert len(lanes[name]) == len(disjoint) == 2 and all(row[-1] == 8 for row in lanes[name])
    registry = tuple(registry)
    held = protected_positions(bodies, registry, True)
    report = compare_menus(bodies, menus, registry, held, 24632026, 24642026)
    report["triangles_verified"] = count
    report["replays"] = replays
    report["attainability"] = {}
    equal_count_domains = tuple(label_domains(body, set(body[:24])) for body in bodies)
    for index, (name, geometry) in enumerate(menus.items()):
        probabilities = []
        for a, i, b, j, span in lanes[name]:
            laws = summarize(tuple(zip(bodies[a][i:i + span], bodies[b][j:j + span])),
                             (equal_count_domains[a], equal_count_domains[b]))
            probabilities.append({"lane": coordinates((a, i, b, j, span)), "rank_law": laws})
        both = prod(Fraction(item["rank_law"]["any_adjacent_hit"]) for item in probabilities)
        witnesses, grade = witness_lanes(bodies, geometry, held, seed=24652026 + index)
        report["attainability"][name] = {"both_lane_rank_probability": str(both), "rank_lanes": probabilities,
                                       "positional_joint_grade": grade, "positional_witnesses": witnesses,
                                       "positional_statuses": dict(Counter(item["status"] for item in witnesses))}
    write_receipt("relaxations.json", report)
    print(json.dumps({
        "grades": {name: item["score"] for name, item in report["menus"].items()},
        "spectrum": {name: {"rank_both": item["both_lane_rank_probability"],
                            "positional": item["positional_statuses"],
                            "joint_positional": item["positional_joint_grade"]}
                     for name, item in report["attainability"].items()},
        "tails": {key: item["inclusive_tail"] for key, item in report["nulls"].items()},
    }))
    print(f"Wall time {time.monotonic() - started:.3f}s")


if __name__ == "__main__":
    main()
