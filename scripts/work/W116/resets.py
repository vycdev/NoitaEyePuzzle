#!/usr/bin/env python3
"""Drop the common inner reset, factoring the two physical atlas components."""

from collections import Counter, defaultdict
import heapq
from itertools import permutations, product
import json
from random import Random
from time import process_time

import closure
import graph
import main
import replay
import schedules


N = main.N


def clocks(offsets, lengths, dwell, settings):
    return tuple(tuple(((t + offsets[b]) // dwell) % settings for t in range(length))
                 for b, length in enumerate(lengths))


def literal_clocks(offsets, lengths, dwell, settings):
    def body(offset, length):
        rows = [setting for setting in range(settings) for _ in range(dwell)]
        return tuple(rows[(offset + t) % len(rows)] for t in range(length))
    return tuple(body(phase, length) for phase, length in zip(offsets, lengths))


def bit_indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def relative_choices(group, dwell, settings):
    for first in range(dwell):
        for suffix in product(range(dwell * settings), repeat=len(group) - 1):
            yield (first, *suffix)


def edge_switches(closed, group, dwell, settings):
    """Precompute all allowed physical edge masks for each body pair and local origins."""
    period = dwell * settings
    by_pair = defaultdict(list)
    for i, (a, b, _) in enumerate(closed):
        if a[0] in group:
            assert b[0] in group
            by_pair[group.index(a[0]), group.index(b[0])].append((i, a[1], b[1]))
    switches = {}
    for body_pair, pairs in by_pair.items():
        switches[body_pair] = {
            (s, r): sum(1 << i for i, ta, tb in pairs if ((ta + s) // dwell) % settings == ((tb + r) // dwell) % settings)
            for s, r in product(range(period), repeat=2)
        }
    return switches


def active_mask(switches, offsets):
    mask = 0
    for (a, b), table in switches.items():
        mask |= table[offsets[a], offsets[b]]
    return mask


def schedules_by_mask(closed, group, dwell, settings):
    switches = edge_switches(closed, group, dwell, settings)
    phase_table = {}
    for offsets in relative_choices(group, dwell, settings):
        used = active_mask(switches, offsets)
        tie = phase_table.setdefault(used, [offsets, 0])
        tie[1] += 1
    return phase_table


def expand_offsets(group, local, length):
    row = [0] * length
    for b, r in zip(group, local):
        row[b] = r
    return row


def independently_selected(pairs, offsets, group, lengths, dwell, settings):
    replica = literal_clocks(offsets, lengths, dwell, settings)
    return sum(1 << i for i, (a, b, _) in enumerate(pairs)
               if a[0] in group and replica[a[0]][a[1]] == replica[b[0]][b[1]])


def tiny():
    rng = Random("W116/H/tiny")
    charts = tuple(permutations(range(5), 4))
    groups = ((0, 1), (2, 3))
    verified = Counter()
    for i in range(24):
        closed = []
        for a, b in groups:
            k = rng.randrange(3, 10)
            closed.extend(((a, ta), (b, tb), ()) for ta, tb in rng.sample(list(product(range(5), repeat=2)), k))
        bodies = [tuple(rng.randrange(4) for _ in range(5)) for _ in range(4)]
        eq = [graph.Edge(j, bodies[a[0]][a[1]], bodies[b[0]][b[1]], b[1] - a[1])
              for j, (a, b, _) in enumerate(closed)]
        true_counts, fast_counts = Counter(), Counter()
        for offsets in product(range(4), repeat=4):
            mask = independently_selected(closed, offsets, range(4), (5,) * 4, 2, 2)
            true_counts[mask] += 1
        left, right = (schedules_by_mask(closed, group, 2, 2) for group in groups)
        for (lm, (_, lc)), (rm, (_, rc)) in product(left.items(), right.items()):
            fast_counts[lm | rm] += lc * rc * 4
        assert true_counts == fast_counts
        exact = predicted = -1
        for mask in sorted(true_counts):
            active = [eq[i] for i in bit_indices(mask)]
            literal = any(all((chart[e.target] - chart[e.source]) % 5 == e.delta % 5 for e in active)
                          for chart in charts)
            cert, components = graph.traverse(active, 5)
            result = None if cert else graph.pack(components, 5, float("inf"))
            allowable = result is not None and result["status"] == "SAT"
            assert literal == allowable
            if literal:
                exact = max(exact, len(active))
            if allowable:
                predicted = max(predicted, len(active))
        assert exact == predicted
        verified["packets"] += 1
        verified["literal_origins"] += 4 ** 4
        verified["distinct_mask_tests"] += len(true_counts)
        verified[f"maximum_{exact}"] += 1
    return dict(verified)


def plant_checks(pairs, closed, groups, regmap):
    output = []
    for i in range(6):
        rng = Random(f"W116/H/shift/{i}")
        offsets = [rng.randrange(15) for _ in main.LENGTHS]
        clock = clocks(offsets, main.LENGTHS, 5, 3)
        plant, _ = schedules.make_plant(pairs, clock, f"W116/H/plant/{i}")
        normalized = offsets.copy()
        for group in groups:
            shift = 5 * (offsets[group[0]] // 5)
            for body in group:
                normalized[body] = (offsets[body] - shift) % 15
        original = independently_selected(closed, offsets, range(len(offsets)), main.LENGTHS, 5, 3)
        replacement = independently_selected(closed, normalized, range(len(offsets)), main.LENGTHS, 5, 3)
        assert original == replacement
        result = closure.checked(list(bit_indices(original)), closed, pairs, regmap,
                                 closure.raw_rows(pairs, closed, plant, plant), float("inf"))
        assert result["status"] == "SAT"
        output.append({"original": offsets, "normalized": normalized, "support": result["physical_pairs"]})
    return output


def local_choices(closed, pairs, group, regmap, token_data, deadline):
    menu = schedules_by_mask(closed, group, 5, 3)
    local_status, assignment_status, outcomes, possible = {}, Counter(), Counter(), []
    edge_table, replay_table = token_data
    direct_keys = {tuple(sorted((a, b))) for a, b, _ in pairs}
    for mask, (origins, count) in menu.items():
        if process_time() >= deadline:
            return None
        replica = independently_selected(closed, expand_offsets(group, origins, len(main.LENGTHS)), group,
                                         main.LENGTHS, 5, 3)
        assert replica == mask
        ids = list(bit_indices(mask))
        graph_data = [edge_table[i] for i in ids]
        cert, components = graph.traverse(graph_data, N)
        independent = graph.union_status(graph_data, N)
        assert independent == (cert["kind"] if cert else "LOCAL_OK")
        direct_count = sum(tuple(sorted(closed[i][:2])) in direct_keys for i in ids)
        if cert:
            total = replay.check_certificate(cert, {i: replay_table[i] for i in ids}, N)
            for i, _ in cert["steps"]:
                closure.check_physical_path(closed[i], pairs, regmap)
            local_status[mask] = {**cert, "sum": total}
        else:
            possible.append((direct_count, len(ids), mask, origins, count))
        outcomes[independent] += 1
        assignment_status[independent] += count
    possible.sort(key=lambda row: (-row[0], -row[1], row[2]))
    return possible, {"by_unique_mask": dict(outcomes), "by_assignment": dict(assignment_status),
                      "certificates": local_status, "menu": len(menu), "group": group}


def joint_candidates(left, right):
    """Merge rows of the Cartesian product in descending support order."""
    def order(i, j):
        a, b = left[i], right[j]
        assert not a[2] & b[2]
        return (-a[0] - b[0], -a[1] - b[1], a[2] | b[2], i, j)

    if not right:
        return
    queue = [order(i, 0) for i in range(len(left))]
    heapq.heapify(queue)
    while queue:
        direct, closed, mask, i, j = heapq.heappop(queue)
        yield (-direct, -closed, mask, left[i], right[j])
        if j + 1 < len(right):
            heapq.heappush(queue, order(i, j + 1))


def big_receipt(artifacts):
    raw = json.dumps(artifacts, separators=(",", ":"), sort_keys=True).encode("utf-8") + b"\n"
    if len(raw) < 750000:
        return artifacts
    dest = main.ROOT / "generated/work_W116/reset_details.json"
    with dest.open("xb") as handle:
        handle.write(raw)
    return {"path": str(dest.relative_to(main.ROOT)), "bytes": len(raw), "sha256": main.digest(raw)}


def study(pairs, closed, groups, regmap, token_data, deadline):
    possible, local = [], []
    for group in groups:
        row = local_choices(closed, pairs, group, regmap, token_data, deadline)
        if row is None:
            return {"status": "CAP_LOCAL"}
        masks, receipt = row
        possible.append(masks)
        local.append(receipt)
    joint_exams = []
    covered_assignments = 0
    potential_joint = len(possible[0]) * len(possible[1])
    potential_joint_assignments = sum(p[4] for p in possible[0]) * sum(p[4] for p in possible[1])
    status = "IMPOSSIBLE"
    for direct, closed_count, mask, a, b in joint_candidates(*possible):
        if process_time() >= deadline:
            status = "CAP_JOINT"
            break
        offsets = [0] * len(main.LENGTHS)
        for bodies, row in zip(groups, (a, b)):
            for i, origin in zip(bodies, row[3]):
                offsets[i] = origin
        check = independently_selected(closed, offsets, range(len(main.LENGTHS)), main.LENGTHS, 5, 3)
        assert check == mask
        ids = list(bit_indices(mask))
        assert len(ids) == closed_count
        result = closure.checked(ids, closed, pairs, regmap, token_data, deadline)
        covered_assignments += a[4] * b[4]
        record = {"direct": direct, "closure": closed_count, "mask": mask, "offsets": offsets,
                  "multiplicity": a[4] * b[4], **result}
        joint_exams.append(record)
        if result["status"] in {"SAT", "SPARSE", "CAP"}:
            status = result["status"]
            if result["status"] == "SAT":
                for i in ids:
                    closure.check_physical_path(closed[i], pairs, regmap)
            break
    return {"status": status, "local": [{k: v for k, v in row.items() if k != "certificates"} for row in local],
            "untested_joint_masks": potential_joint - len(joint_exams),
            "untested_normalized_assignments": potential_joint_assignments - covered_assignments,
            "examined_joint_masks": len(joint_exams), "examined_normalized_assignments": covered_assignments,
            "last_joint": joint_exams[-1] if joint_exams else None,
            "details": big_receipt({"local": [row["certificates"] for row in local], "joint": joint_exams[:-1]})}


def run():
    start = process_time()
    atlas, pairs, atlas_groups, regmap, _ = main.load_geometry()
    closed, _ = closure.closed_pairs(pairs, regmap)
    groups = tuple(tuple(sorted({a[0] for left, right, tags in pairs if any(tag in cores for tag in tags)
                                 for a in (left, right)})) for cores in atlas_groups)
    assert tuple(map(len, groups)) == (3, 4) and not set(groups[0]) & set(groups[1])
    oracle = tiny()
    plants = plant_checks(pairs, closed, groups, regmap)
    raw, bodies, physical = main.load_eye()
    result = study(pairs, closed, groups, regmap, closure.raw_rows(pairs, closed, bodies, physical), process_time() + 300)
    result.update(tiny=oracle, plants=plants, atlas_sha256=main.digest(atlas),
                  input_sha256={path: main.digest(data) for path, data in raw.items()},
                  code_sha256=main.digest(main.Path(__file__).read_bytes()), cpu_s=process_time() - start)
    main.dump("resets.json", result)
    print(f"resets: {result['status']}; {result['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    run()
