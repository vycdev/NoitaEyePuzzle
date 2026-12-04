"""Finite geometric and incidence ceilings for deeper physical-row placements."""

import itertools
import time
from collections import Counter, defaultdict

from replay import blocks, catalogue, covered_at, physical_points, reconstruct, utc
from screen import HOLD, PANELS, TRAIN, eligible, group_data, masks_for, observe, opportunity, read_cores, read_csv, write_json

SPLITS = tuple(itertools.combinations(PANELS, 4))
MASKED = ("both", "opening")


def menus(panels):
    widest = max(len(row.cells) for rows in panels.values() for row in rows)
    max_inward = widest - 8
    choices = [(head, tail) for head in range(max_inward + 1) for tail in range(max_inward + 1 - head)]
    return max_inward, choices


def common_placements(points_by_offset, flat, native, ranges, with_atlas):
    result = []
    hist = Counter()
    split_counts = Counter()
    any_geometric = any_joint = 0
    maximum = 0
    for offset, points in points_by_offset.items():
        data = group_data(points)
        replayed, _ = physical_points(native, ranges, offset, atlas=with_atlas)
        assert [list(replayed[p]) for p in PANELS] == [
            [(q.row.number, q.row.start + q.head, q.row.start + q.tail) for q in points[p]]
            for p in PANELS
        ]
        literals = {p: blocks(flat[p], replayed[p]) for p in PANELS}
        assert data == literals
        # Independently identify all three-row witnesses once for this offset.
        by_ending = defaultdict(list)
        for panel in PANELS:
            for head, ending in literals[panel]:
                by_ending[ending].append((panel, head))
        triple_roles = defaultdict(set)
        for ending, rows in by_ending.items():
            same_head_panels = defaultdict(set)
            for panel, head in rows:
                same_head_panels[head].add(panel)
            for three in itertools.combinations(rows, 3):
                if len({head for _, head in three}) < 3:
                    continue
                names = [name for name, _ in three]
                for i, held_panel in enumerate(names):
                    prior = {name for j, name in enumerate(names) if j != i}
                    if held_panel not in prior:
                        triple_roles[ending].add((held_panel, frozenset(prior), frozenset(same_head_panels[three[i][1]])))
        fixed = opportunity(data)
        exact_score = observe(data)
        highest, geometry, joint = 0, 0, 0
        first_joint = None
        for hold in SPLITS:
            held = frozenset(hold)
            tr = tuple(p for p in PANELS if p not in held)
            row_bound = opportunity(data, tr, hold)
            upper = sum(
                any(h in held and train.isdisjoint(held) and seen.issubset(held) for h, train, seen in options)
                for options in triple_roles.values()
            )
            assert row_bound["forward_ending_ceiling"] == upper
            eligible_floor = row_bound["geometry"]["passes"]
            enough = eligible_floor and upper >= 3
            split_counts["eligible_pairs"] += eligible_floor
            split_counts["joint_pairs"] += enough
            geometry += eligible_floor
            joint += enough
            highest = max(highest, upper)
            hist[upper] += 1
            if enough and first_joint is None:
                first_joint = {
                    "held_panels": hold,
                    "opportunity": row_bound,
                    "replayed_endpoint_sites": {
                        p: [(site, head, tail, *pair) for (site, head, tail), pair in zip(replayed[p], literals[p])]
                        for p in PANELS
                    },
                }
        any_geometric += geometry > 0
        any_joint += joint > 0
        maximum = max(maximum, highest)
        result.append({
            "offsets": offset,
            "fixed_rows": fixed["geometry"]["rows"],
            "fixed_panels": fixed["geometry"]["panels"],
            "fixed_qualified": fixed["training_qualified"],
            "fixed_oracle": fixed["forward_ending_ceiling"],
            "fixed_selected_T": exact_score["T"],
            "any_split_oracle": highest,
            "eligible_splits": geometry,
            "joint_splits": joint, "first_joint_witness": first_joint,
        })
    return {
        "placements": result, "max_oracle": maximum, "split_transfer_histogram": dict(hist),
        "eligible_placement_count": any_geometric, "joint_placement_count": any_joint,
        "placement_split_counts": dict(split_counts),
    }


def row_options(points_by_offset):
    by_row = defaultdict(dict)
    for (a, b), points in points_by_offset.items():
        for panel in PANELS:
            for point in points[panel]:
                head, ending = point.groups()
                site = (panel, point.row.number)
                key = (head, ending)
                witness = (max(a, b), a, b, point.row.start + point.head, point.row.start + point.tail)
                if key not in by_row[site] or witness < by_row[site][key]:
                    by_row[site][key] = witness
    return by_row


def triple_witnesses(by_row):
    by_group = defaultdict(lambda: defaultdict(dict))
    for site, groups in by_row.items():
        for (head, ending), witness in groups.items():
            by_group[ending][site][head] = witness
    result = defaultdict(list)
    row_bits = {site: 1 << i for i, site in enumerate(by_row)}
    for ending, placements in by_group.items():
        train = [site for site in placements if site[0] in TRAIN]
        held = [site for site in placements if site[0] in HOLD]
        for (first, second), third in itertools.product(itertools.combinations(train, 2), held):
            sites = (first, second, third)
            # If a head outside a row's best three is used, at least one of the
            # best three differs from the two other chosen heads.
            top = [sorted(placements[site].items(), key=lambda entry: (entry[1], entry[0]))[:3] for site in sites]
            feasible = [
                (max(row_info[0] for _, row_info in choice), choice)
                for choice in itertools.product(*top)
                if len({head for head, _ in choice}) == 3
            ]
            if feasible:
                depth, choice = min(feasible)
                result[ending].append((depth, sum(row_bits[site] for site in sites), tuple(zip(sites, choice))))
    return result


def pack(groups, wanted, used=0, start=0):
    if not wanted:
        return ()
    for i in range(start, len(groups) - wanted + 1):
        ending, choices = groups[i]
        for depth, mask, witness in choices:
            if used & mask:
                continue
            remainder = pack(groups, wanted - 1, used | mask, i + 1)
            if remainder is not None:
                return ((ending, witness),) + remainder
    return None


def independent_variable_radius(radius, flat, native, ranges, with_atlas):
    rows = defaultdict(set)
    for head, tail in itertools.product(range(radius + 1), repeat=2):
        points, _ = physical_points(native, ranges, (head, tail), atlas=with_atlas)
        for panel in PANELS:
            for site, h, t in points[panel]:
                rows[(panel, site)].add((flat[panel][h:h + 2], flat[panel][t:t + 2]))
    ends = defaultdict(lambda: defaultdict(set))
    for site, values in rows.items():
        for head, tail in values:
            ends[tail][site].add(head)
    combos = {}
    for ending, sites in ends.items():
        edges = []
        for triple in itertools.combinations(sites, 3):
            if sum(panel in HOLD for panel, _ in triple) != 1:
                continue
            a, b, c = (sites[site] for site in triple)
            if len(a | b | c) >= 3 and min(len(a | b), len(a | c), len(b | c)) >= 2:
                edges.append(frozenset(triple))
        if edges:
            combos[ending] = edges
    for k in range(min(4, len(combos)), -1, -1):
        if any(
            len(set().union(*selected)) == 3 * k
            for groups in itertools.combinations(combos, k)
            for selected in itertools.product(*(combos[g] for g in groups))
        ):
            return frozenset(rows), len(combos), k
    raise AssertionError("an empty packing must be feasible")


def variable_placements(points_by_offset, max_inward, flat, native, ranges, with_atlas):
    placements = row_options(points_by_offset)
    earliest_row = {site: min(hit[0] for hit in values.values()) for site, values in placements.items()}
    witnesses = triple_witnesses(placements)
    results, first = [], {}
    for radius in range(max_inward + 1):
        sites = {site for site, depth in earliest_row.items() if depth <= radius}
        counts = Counter(panel for panel, _ in sites)
        groups = [(ending, [hit for hit in row_hits if hit[0] <= radius]) for ending, row_hits in witnesses.items()]
        groups = sorted(((ending, hits) for ending, hits in groups if hits), key=lambda x: (len(x[1]), x[0]))
        found = pack(groups, min(len(groups), 4))
        ceiling = min(len(groups), 4)
        while found is None:
            ceiling -= 1
            found = pack(groups, ceiling)
        other_sites, other_n, other_max = independent_variable_radius(radius, flat, native, ranges, with_atlas)
        assert (sites, len(groups), ceiling) == (other_sites, other_n, other_max)
        held_counts = {p: counts[p] for p in HOLD}
        results.append({
            "radius": radius, "rows_by_panel": dict(counts), "held_rows": sum(held_counts.values()),
            "held_panels": sum(n > 0 for n in held_counts.values()), "ending_candidates": len(groups),
            "simultaneous_ending_ceiling_capped_at_four": ceiling,
        })
        for goal in range(1, ceiling + 1):
            first.setdefault(goal, {"radius": radius, "witnesses": found[:goal]})
    return {"radii": results, "first_witnesses": first}


def clip_to_masks(points_by_offset):
    """Choose one exposure per row by masks and offsets alone."""
    chosen = {}
    for (a, b), points in points_by_offset.items():
        for panel in PANELS:
            for pt in points[panel]:
                key = (panel, pt.row.number)
                cost = (a + b, a)
                if key not in chosen or cost < chosen[key][0]:
                    chosen[key] = (cost, pt)
    return {
        panel: [value[1] for key, value in sorted(chosen.items()) if key[0] == panel]
        for panel in PANELS
    }


def main():
    start, tick = utc(), time.perf_counter()
    panels, cores = read_csv(), read_cores()
    flat, native, _ = reconstruct()
    ranges = catalogue()
    max_inward, choices = menus(panels)
    result = {}
    for name in MASKED:
        with_atlas = name == "both"
        masks = masks_for(cores, atlas=with_atlas)
        placements = {offset: eligible(panels, masks, offset) for offset in choices}
        common = common_placements(placements, flat, native, ranges, with_atlas)
        variable = variable_placements(placements, max_inward, flat, native, ranges, with_atlas)
        clipped = opportunity(group_data(clip_to_masks(placements)))
        any_group = {
            p: sum(sum(i not in masks[p] for i in range(row.start, row.start + len(row.cells))) >= 8 for row in panels[p])
            for p in PANELS
        }
        from_rows = {}
        for panel in PANELS:
            unmasked_width = Counter(
                row for index, row, _ in native[panel]
                if not covered_at(index, ranges[panel], True, with_atlas)
            )
            from_rows[panel] = sum(count >= 8 for count in unmasked_width.values())
        assert any_group == from_rows
        assert all(variable["radii"][-1]["rows_by_panel"].get(p, 0) <= any_group[p] for p in PANELS)
        assert clipped["geometry"]["by_panel"] == {p: variable["radii"][-1]["rows_by_panel"].get(p, 0) for p in HOLD}
        result[name] = {
            "common": common, "variable": variable, "clipped": clipped,
            "necessary_eight_unmasked_cells_by_panel": any_group,
        }
        print(name, "common max oracle", common["max_oracle"], "clipped", clipped, "variable last", variable["radii"][-1])
    write_json("deeper.json", {
        "start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - tick,
        "placements_per_mask": len(choices), "splits_per_placement": len(SPLITS),
        "max_inward": max_inward, "masks": result,
    })


if __name__ == "__main__":
    main()
