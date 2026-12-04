"""Regenerate support counts and reconcile the W271 frontier and CPU ledger."""

from itertools import combinations
from math import comb, perm

from center_supports import SecondLabelCover
from geometry import CELL_SECONDS, CUT_CAP, LENGTHS, MENU, RESULTS, frame, prior, read_json, write_receipt
from marginal48 import ranking


def audit_supports(tape, length, cap, count, traversals):
    rank = ranking(tape, tape, length)
    expected = []
    for label in rank[:count]:
        residue_count = len({tick % length for tick in tape[label]})
        expected.append(comb(length - residue_count, cap - residue_count) if residue_count <= cap else 0)
    if len(traversals) != 2 or any(len(rows) != len(expected) for rows in traversals):
        raise ValueError("A terminal proof lacks a complete independent anchor traversal")
    for rows in traversals:
        for index, (row, total) in enumerate(zip(rows, expected, strict=True)):
            if (row["anchor_rank"] != index or row["status"] != "EXHAUSTED"
                    or row["supports"] != total or row["possible_supports"] != total):
                raise ValueError("A terminal support count disagrees with literal residue arithmetic")
    return sum(expected)


def audit_cover_search(tape, length, cap, direction, rows, first_anchor=0):
    rank = ranking(tape, tape, length)
    model = SecondLabelCover([tape[x] for x in rank], length)
    prefix = len(rank) - length + 1
    if len(rows) + first_anchor != prefix:
        raise ValueError("A pruned terminal proof omits an anchor")
    for anchor, row in enumerate(rows, first_anchor):
        plan = model.cover(anchor, cap, direction)
        masks = plan.pop("masks")
        if (row["anchor_rank"] != anchor or row["status"] != "EXHAUSTED"
                or any(row["cover"][key] != value for key, value in plan.items())
                or row["cover"]["masks_sha256"] != prior.prior.digest(masks)
                or row["finished_masks"] != len(masks) or row["supports"] != plan["menu"]):
            raise ValueError("Saved pruned support cover does not replay")
    return sum(row["supports"] for row in rows)


def audit_cover_receipts(receipt, labels):
    indices = {label: row for row, label in enumerate(sorted(labels))}
    recent = [row for row in receipt["candidates"] if "conflict" in row]
    if sum(bool(row.get("added")) for row in recent) > CUT_CAP:
        raise ValueError("An allocation exceeded the frozen new-cut menu")
    archived = [row for row in receipt.get("archive", []) if "covers" in row]
    count = 0
    for cut in [*archived, *(row["conflict"] for row in recent)]:
        period = cut["length"]
        cap = receipt["ceilings"][1 + LENGTHS.index(period)]
        parts = [tuple(row["labels"]) for row in cut["covers"]]
        if cut["ceiling"] != cap or parts != list(combinations(cut["labels"], 5)):
            raise ValueError("Saved cut does not cover every required quintuplet at its own ceiling")
        for cover in cut["covers"]:
            expected = perm(period - 1, 4)
            nonnegative = (len(cover["rejected_prefixes"]) == 5
                           and all(type(value) is int and value >= 0
                                   for value in cover["rejected_prefixes"]))
            leaf_total = sum(value * perm(period - depth, 5 - depth)
                             for depth, value in enumerate(cover["rejected_prefixes"], 1))
            if (not nonnegative or leaf_total != expected or cover["tuples"] != expected
                    or cover["anchor_index"] != indices[cover["labels"][-1]]):
                raise ValueError("Saved quintuplet cover omits an anchored origin tuple")
            count += 1
    return count


def main():
    report = {}
    for name in ("frontier", "replay", "quartet_census", "batched_census", "marginal_frontier",
                 "resumed_anchors", "root_relaxation", "ceiling18_marginals", "full_size_plants"):
        report[name] = read_json(RESULTS / f"{name}.json")
    for name in ("center_supports", "continued_ceiling18"):
        path = RESULTS / f"{name}.json"
        if path.is_file():
            report[name] = read_json(path)
    ticks, _, _, digest = frame()
    if any(value.get("frame_sha256", digest) != digest for value in report.values()):
        raise ValueError("A result uses a different Eye suffix scope")
    primary = report["frontier"]
    caps = [item["ceilings"] for item in primary["tested"]]
    if caps != [[10, *pair] for pair in MENU]:
        raise ValueError("Primary run does not cover the five declared allocations")
    controls = report["full_size_plants"]["tickets"]
    if len(controls) != 4 or any(sum(row["supplied"]["read_sites"]) != 48
                                 or row["supplied"]["emitted_events"] != 906 for row in controls):
        raise ValueError("Full-size controls did not verify all four positive physical witnesses")
    by_marginal = {row["index"]: row for row in report["marginal_frontier"]["tested"]}
    extensions = {row["index"]: row for row in report["ceiling18_marginals"]["tested"]}
    resumed = {row["index"]: row for row in report["resumed_anchors"]["tested"]}
    root = {row["index"]: row for row in report["root_relaxation"]["tested"]}
    census = {row["index"]: row for row in report["quartet_census"]["allocations"]}
    floor = dict.fromkeys(LENGTHS, 17)
    finished = []
    origin_covers = 0
    for item in primary["tested"]:
        index, status = item["index"], item["status"]
        receipt = read_json(RESULTS / f"split_{index}.json")
        if status != receipt["status"] or item["cpu_seconds"] != receipt["cpu_seconds"]:
            raise ValueError("Primary allocation receipts disagree")
        origin_covers += audit_cover_receipts(receipt, ticks)
        charged = item["cpu_seconds"] + census[index]["cpu_seconds"]
        close = {}
        if status == "EXCLUDED_SPLIT":
            close = {"mechanism": "coupled_projection", "certificate": receipt["certificate"]["method"]}
        if index in by_marginal:
            row = by_marginal[index]
            extra_cpu = (row["projection_cpu_seconds_through_marginal"]
                         - receipt.get("projection_cpu_seconds", receipt["cpu_seconds"])
                         - census[index]["cpu_seconds"])
            if extra_cpu < -1e-7:
                raise ValueError("Marginal ledger omits previous work")
            charged += extra_cpu
            continu = resumed.get(index, {})
            charged += continu.get("cpu_seconds", 0)
            if row["status"] == "EXCLUDED_SPLIT" or continu.get("status") == "EXCLUDED_SPLIT":
                first, second = [row[mode]["anchors"] for mode in ("primary", "independent")]
                if continu.get("status") == "EXCLUDED_SPLIT":
                    ordered = [first, second]
                    d = continu["continued_direction"]
                    count = continu["previously_completed_anchors"]
                    ordered[d] = ordered[d][:count] + continu["visited"]
                    first, second = ordered
                anchor = row["anchor_bound"]
                n, width = row["length"], row["ceiling"]
                labels = ranking(ticks, ticks, n)
                if anchor["labels"] != labels[:anchor["size"]]:
                    raise ValueError("Marginal closure uses a different label ordering")
                count = audit_supports(ticks, n, width, anchor["size"], [first, second])
                close = {"mechanism": "marginal_supports", "length": n, "ceiling": width,
                         "supports_per_traversal": count, "anchors": anchor["size"]}
                if anchor["source"] == "EXACT_OCCUPANCY":
                    if anchor["size"] != len(labels) - n + 1:
                        raise ValueError("Universal anchor prefix has the wrong occupancy bound")
                    floor[n] = max(floor[n], width + 1)
        if index in root:
            row = root[index]
            charged += row.get("cpu_seconds", 0)
            if row["status"] == "EXCLUDED_SPLIT":
                if row["proof"]["box_lower"] <= row["proof"]["integer_upper"]:
                    raise ValueError("Terminal weighted root does not give a contradiction")
                close = {"mechanism": "weighted_root"}
        if index in extensions:
            row = extensions[index]
            charged += row.get("cpu_seconds", 0)
            if row["status"] == "EXCLUDED_SPLIT":
                n, width = row["length"], row["ceiling"]
                prefix = len(ticks) - n + 1
                if row["anchor_prefix"] != prefix:
                    raise ValueError("Ceiling-18 test changed the universal anchor premise")
                count = audit_supports(ticks, n, width, prefix,
                                       [row[mode]["anchors"] for mode in ("primary", "independent")])
                floor[n] = max(floor[n], width + 1)
                close = {"mechanism": "marginal_supports", "length": n, "ceiling": width,
                         "supports_per_traversal": count, "anchors": prefix}
        continuation = report.get("continued_ceiling18", {})
        if continuation.get("index") == index:
            charged += continuation["cpu_seconds"]
            if continuation["status"] == "EXCLUDED_SPLIT":
                row = extensions[index]
                p, cap = row["length"], row["ceiling"]
                first = continuation["retained_complete_anchors"]
                prior_a = row["primary"]["anchors"]
                prior_b = row["independent"]["anchors"]
                supports = audit_supports(ticks, p, cap, len(ticks) - p + 1, [prior_b, prior_b])
                retained = audit_supports(ticks, p, cap, first, [prior_a[:first], prior_b[:first]])
                tail = audit_cover_search(ticks, p, cap, 1, continuation["continued"], first)
                floor[p] = max(floor[p], cap + 1)
                close = {"mechanism": "continued_marginal_supports", "length": p, "ceiling": cap,
                         "alternate_unpruned_supports": supports,
                         "primary_unpruned_supports": retained, "primary_pruned_visits": tail}
        center = report.get("center_supports", {})
        if center.get("index") == index:
            charged += center["cpu_seconds"]
            if center["status"] == "EXCLUDED_SPLIT":
                p, cap = center["length"], center["ceiling"]
                counts = [audit_cover_search(ticks, p, cap, direction, center[mode]["anchors"])
                          for direction, mode in enumerate(("first", "independent"))]
                floor[p] = max(floor[p], cap + 1)
                close = {"mechanism": "pruned_marginal_supports", "length": p, "ceiling": cap,
                         "support_visits_by_traversal": counts}
        charged += report["batched_census"]["shared_charge_per_allocation"]
        if charged > CELL_SECONDS + 1e-7:
            raise ValueError(f"Allocation {index} exceeds its complete CPU ledger")
        if close:
            status = "EXCLUDED_SPLIT"
        finished.append({"index": index, "ceilings": item["ceilings"], "status": status,
                         "charged_cpu_seconds": charged, "terminal": close})
    open_frontier = [row["ceilings"] for row in finished if row["status"] == "UNKNOWN"]
    decision = "FLOOR_48" if open_frontier else "FLOOR_49"
    if any(row["status"] == "FEASIBLE_48" for row in finished):
        decision = "ATTAINS_48"
    independent_cells = report["batched_census"]["cells"]
    write_receipt("decision", {"frame_sha256": digest, "open_frontier": open_frontier,
                              "allocations": finished, "decision": decision,
                              "independent_long_cycle_floors": floor,
                              "shared_quartet_cells_verified": len(independent_cells),
                              "full_size_verified_controls": len(controls),
                              "checked_quintuplet_cover_arithmetic": origin_covers,
                              "utc": prior.placement.stamp()})


if __name__ == "__main__":
    main()
