"""Frozen W245 exact, phase-agnostic and independent-catalogue follow-ups."""

import argparse
import itertools
import json
import random
import sys
import time
from collections import Counter

from exact_null import label_domains, run_controls, summarize
from replay import audit_corpus, audit_geometry, audit_score
from screen import (PANELS, ROOT, Core, OPENING, build_geometry, ensure_core_patterns, literal_hits,
                    load_atlas, load_csv, sample_labels, score, summarize_geometry, write_receipt)


N_DRAWS = 399
BODY_PROPOSAL_CAP = 10_000


def protected_positions(bodies, cores, extend):
    held = [set(range(min(OPENING, len(body)))) for body in bodies]
    for row in cores:
        a, b = row.first, row.second
        held[a].update(range(row.start, row.start + row.length))
        held[b].update(range(row.other_start, row.other_start + row.length))
        if extend:
            for k in (-1, row.length):
                _, i, _, j = row.cell(k)
                if 0 <= i < len(bodies[a]) and 0 <= j < len(bodies[b]):
                    held[a].add(i)
                    held[b].add(j)
    return held


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def positional_packets(bodies, seed, held, tally, count=N_DRAWS):
    rng = random.Random(seed)
    free = [tuple(i for i in range(len(body)) if i not in protected)
            for body, protected in zip(bodies, held)]
    histograms = [Counter(body) for body in bodies]
    for trial in range(count):
        packet = []
        for p, body in enumerate(bodies):
            values = [body[i] for i in free[p]]
            candidate = list(body)
            for attempt in range(1, BODY_PROPOSAL_CAP + 1):
                rng.shuffle(values)
                for i, value in zip(free[p], values):
                    candidate[i] = value
                if no_doubles(candidate):
                    break
            else:
                raise RuntimeError(f"Positional reference cap at packet {trial + 1}, panel {PANELS[p]}")
            tally[PANELS[p]]["proposals"] += attempt
            tally[PANELS[p]]["max_tries"] = max(attempt, tally[PANELS[p]]["max_tries"])
            assert Counter(candidate) == histograms[p]
            assert all(candidate[i] == body[i] for i in held[p])
            packet.append(tuple(candidate))
        yield tuple(packet)


def position_proof(bodies, held, opportunities):
    """Exhibit a legal move, or a frozen/constant-inventory reason for each endpoint."""
    result = []
    cells = {endpoint for a, i, b, j in opportunities for endpoint in ((a, i), (b, j))}
    for p, i in sorted(cells):
        record = {"cell": [PANELS[p], i], "initial": bodies[p][i]}
        if i in held[p]:
            result.append(dict(record, status="protected"))
            continue
        free = [j for j in range(len(bodies[p])) if j not in held[p]]
        movable = False
        for j in free:
            if bodies[p][i] == bodies[p][j]:
                continue
            candidate = list(bodies[p])
            candidate[i], candidate[j] = candidate[j], candidate[i]
            if no_doubles(candidate):
                result.append(dict(record, status="movable", replacement=candidate[i], swap_with=j))
                movable = True
                break
        if not movable:
            constant = all(bodies[p][j] == bodies[p][i] for j in free)
            result.append(dict(record, status="constant_inventory" if constant else "no_swap_witness"))
    return result


def reference_scores(bodies, menus, core_union, mode, seed, held=None):
    """Replay each packet against every menu and retain the whole-menu rank."""
    reports = {key: [] for key in menus}
    tally = {name: {"proposals": 0, "max_tries": 0} for name in PANELS}
    packets = (sample_labels(bodies, seed, N_DRAWS) if mode == "equal_count" else
               positional_packets(bodies, seed, held, tally))
    for packet in packets:
        ensure_core_patterns(core_union, packet)
        for key, geometry in menus.items():
            hits = literal_hits(geometry.flank_cells, packet)
            grade, _, _ = score(hits)
            audit_score(packet, geometry.flank_cells, hits, grade)
            reports[key].append(grade)
    joint = list(map(max, zip(*reports.values())))
    return {
        "seed": seed, "count": len(joint), "by_menu": reports, "joint": joint,
        "frequency": {str(key): value for key, value in sorted(Counter(joint).items())},
        "body_sampler": None if held is None else tally,
    }


def exact_arm(bodies, atlas):
    checked = run_controls()
    selected = tuple(core for core in atlas if abs(core.displacement) == 1)
    geometry = build_geometry(tuple(map(len, bodies)), atlas, selected)
    confirmed = audit_geometry(bodies, atlas, selected, geometry)
    lane = sorted(geometry.flank_cells)
    assert len(lane) == 8
    assert all(a == lane[0][0] and b == lane[0][2] and i == lane[0][1] + ordinal
               and j == lane[0][3] + ordinal for ordinal, (a, i, b, j) in enumerate(lane))
    a, _, b, _ = lane[0]
    pairs = tuple((bodies[a][i], bodies[b][j]) for _, i, _, j in lane)
    base_held = [set(range(OPENING)) for _ in bodies]
    core_held = protected_positions(bodies, atlas, False)
    exact = {}
    for name, protected in (("opening_equal_count", base_held), ("opening_and_cores_equal_count", core_held)):
        fixed = [{body[i] for i in keep} for body, keep in zip(bodies, protected)]
        exact[name] = summarize(pairs, (label_domains(bodies[a], fixed[a]), label_domains(bodies[b], fixed[b])))
    guards_held = protected_positions(bodies, atlas, True)
    positional = reference_scores(bodies, {"offset_one": geometry}, atlas, "positional", 24532026, guards_held)
    return {
        "exact_controls": checked, "exact_laws": exact, "positional": positional,
        "positions": position_proof(bodies, guards_held, lane),
        "positions_free_by_panel": [len(body) - len(held) for body, held in zip(bodies, guards_held)],
        "replay": confirmed,
    }


def compare_menus(bodies, menus, core_union, positional_held, equal_seed, position_seed):
    observed = {key: summarize_geometry(geometry, bodies) for key, geometry in menus.items()}
    joint_observed = max(tuple(result["score"]) for result in observed.values())
    nulls = {
        "equal_count": reference_scores(bodies, menus, core_union, "equal_count", equal_seed),
        "positional": reference_scores(bodies, menus, core_union, "positional", position_seed, positional_held),
    }
    for report in nulls.values():
        count = sum(draw >= joint_observed for draw in report["joint"])
        report["ge"] = count
        report["inclusive_tail"] = (1 + count) / (1 + report["count"])
    return {"menus": observed, "joint_observed": joint_observed, "nulls": nulls}


def phase_agnostic_arm(bodies, atlas):
    lengths = tuple(map(len, bodies))
    geometry = build_geometry(lengths, atlas, atlas)
    confirmed = audit_geometry(bodies, atlas, atlas, geometry)
    held = protected_positions(bodies, atlas, True)
    receipt = compare_menus(bodies, {"all_offsets": geometry}, atlas, held, 24542026, 24552026)
    receipt["replay"] = confirmed
    receipt["by_displacement"] = {}
    for displacement in sorted({core.displacement for core in atlas}):
        selected = tuple(core for core in atlas if core.displacement == displacement)
        restricted = build_geometry(lengths, atlas, selected)
        audit_geometry(bodies, atlas, selected, restricted)
        hits = literal_hits(restricted.flank_cells, bodies)
        receipt["by_displacement"][displacement] = {
            "rows": [row.id for row in selected], "opportunities": len(restricted.flank_cells),
            "score": score(hits)[0], "ceiling": score(set(restricted.flank_cells))[0],
        }
    return receipt


def w160_cores(metadata):
    sys.path.insert(0, str(ROOT / "scripts/work/W160"))
    from catalogues import RECIPES, catalogue, independent_catalogue

    full = tuple(tuple(item[4] for item in occurrences) for occurrences in metadata.values())
    expected_sizes = {"january_50_5": (18, 39), "september_100_3": (15, 42),
                      "constructive_100_2": (18, 56)}
    registered = {}
    details = {}
    for key, recipe in RECIPES.items():
        patterns, stats = catalogue(full, recipe)
        other, replay_stats, removed = independent_catalogue(full, recipe)
        assert patterns == other, key
        assert set(stats["removed_signatures"]) == removed, key
        assert all(stats[field] == count for field, count in replay_stats.items()), key
        assert (stats["patterns"], stats["instances"]) == expected_sizes[key]
        entries = []
        omitted = Counter()
        for index, pattern in enumerate(patterns, 1):
            trim_left = pattern.core.start
            width = len(pattern.core)
            for (p, i), (q, j) in itertools.combinations(pattern.starts, 2):
                a, start, b, other_start = p, i + trim_left - 1, q, j + trim_left - 1
                if a == b:
                    omitted["same_panel"] += 1
                    continue
                if b < a:
                    a, start, b, other_start = b, other_start, a, start
                if min(start, other_start) < 0:
                    omitted["frame"] += 1
                    continue
                entries.append(Core(f"{key}:{index}:{p},{i}-{q},{j}", a, start, b, other_start, width))
        registered[key] = tuple(entries)
        details[key] = {
            "retained_patterns": stats["patterns"], "retained_instances": stats["instances"],
            "interpanel_body_registrations": len(entries), "omitted_occurrence_pairs": dict(omitted),
            "offset_one_registrations": [[row.id, PANELS[row.first], row.start, PANELS[row.second],
                                         row.other_start, row.length] for row in entries if abs(row.displacement) == 1],
        }
    return registered, details


def catalogue_arm(bodies, metadata, atlas):
    lengths = tuple(map(len, bodies))
    registered, details = w160_cores(metadata)
    union = atlas + tuple(itertools.chain.from_iterable(registered.values()))
    ensure_core_patterns(union, bodies)
    strict_held = protected_positions(bodies, union, True)
    replays = {}
    menus = {}
    for key, rows in registered.items():
        kept = tuple(row for row in rows if abs(row.displacement) == 1)
        for name, blocked in (("recipe_plus_atlas", atlas + rows), ("all_recipes_plus_atlas", union)):
            label = f"{key}:{name}"
            geometry = build_geometry(lengths, rows, kept, mask_cores=blocked)
            replays[label] = audit_geometry(bodies, rows, kept, geometry, mask_cores=blocked)
            menus[label] = geometry
    receipt = compare_menus(bodies, menus, union, strict_held, 24562026, 24572026)
    receipt["replay"] = replays
    receipt["recipes"] = details
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("exact", "phase_agnostic", "catalogues"))
    args = parser.parse_args()
    started = time.monotonic()
    atlas = load_atlas()
    values, metadata = load_csv()
    bodies, count = audit_corpus(values, metadata)
    ensure_core_patterns(atlas, bodies)
    if args.arm == "exact":
        receipt = exact_arm(bodies, atlas)
        message = {"exact_laws": receipt["exact_laws"], "positional_frequency": receipt["positional"]["frequency"]}
    else:
        receipt = phase_agnostic_arm(bodies, atlas) if args.arm == "phase_agnostic" else catalogue_arm(bodies, metadata, atlas)
        message = {"menus": {key: {k: row[k] for k in ("core_opportunities", "core_hits", "flank_opportunities", "score", "ceiling")}
                             for key, row in receipt["menus"].items()}, "joint_observed": receipt["joint_observed"],
                   "tails": {key: row["inclusive_tail"] for key, row in receipt["nulls"].items()}}
    receipt["triangles_verified"] = count
    write_receipt(f"{args.arm}.json", receipt)
    print(json.dumps(message))
    print(f"Wall time {time.monotonic() - started:.3f}s")


if __name__ == "__main__":
    main()
