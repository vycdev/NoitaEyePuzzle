"""Reconcile W271's two continuations, independently checking their forced masks."""

from hashlib import sha256
from math import comb
import time

import final_audit
from geometry import CELL_SECONDS, RESULTS, frame, prior, read_json, write_receipt
from decide48 import cpu


def completion(period, cap, sites):
    width = len(sites)
    return 0 if width > cap else comb(period - width, cap - width)


def mask_integer(sites):
    return sum(2 ** site for site in sites)


def literal_cover(ranked, anchor, cap, period, direction):
    """Build the same cover with immutable sets and literal modular shifts."""
    fixed = ranked[anchor]
    direct = completion(period, cap, fixed)
    if not direct:
        return {"kind": "anchor_oversized", "menu": 0, "direct_menu": 0}, []
    later = range(anchor + 1, len(ranked))
    shifts = range(1, period)

    candidates = {(label, origin): fixed.union((residue + origin) % period
                                                for residue in ranked[label])
                  for label in later for origin in shifts}
    weights = {edge: completion(period, cap, sites) for edge, sites in candidates.items()}
    if direction == 0:
        origin = min(shifts, key=lambda offset:
                     (sum(weights[label, offset] for label in later), offset))
        rule = {"kind": "forced_origin", "origin": origin}
        choices = [(label, origin) for label in later]
    else:
        ordering = sorted(later, key=lambda label:
                          (sum(weights[label, offset] for offset in shifts), label))
        group = ordering[:len(later) - period + 2]
        if len(set(later).difference(group)) != period - 2:
            raise ValueError("The chosen label set is not forced by occupancy")
        rule = {"kind": "forced_label_set", "labels": group}
        choices = [(label, origin) for label in group for origin in shifts]
    raw = {candidates[edge] for edge in choices if weights[edge]}
    ordered = sorted(raw, key=lambda sites: (len(sites), mask_integer(sites)))
    kept = []
    for sites in ordered:
        if not any(smaller.issubset(sites) for smaller in kept):
            kept.append(sites)
    menu = sum(completion(period, cap, sites) for sites in kept)
    if menu > direct:
        return {"kind": "all_anchor_supports", "menu": direct, "direct_menu": direct}, [fixed]
    return {**rule, "menu": menu, "direct_menu": direct}, kept


def check_row(row, ranked, period, cap, direction):
    anchor = row["anchor_rank"]
    if not 0 <= anchor <= len(ranked) - period:
        raise ValueError("Anchor is outside the universal occupancy prefix")
    rule, masks = literal_cover(ranked, anchor, cap, period, direction)
    expected = {**rule, "forced_masks": len(masks),
                "masks_sha256": prior.prior.digest(list(map(mask_integer, masks)))}
    if row["cover"] != expected:
        raise ValueError("Preserved mask-cover premise differs from independent modular sets")
    if row["status"] == "EXHAUSTED":
        if row["supports"] != expected["menu"] or row["finished_masks"] != len(masks):
            raise ValueError("Exhausted row omits visits or a forced mask")
    return expected["menu"]


def check_searches(receipt, sources, modes, cap, period, mutated_controls):
    ordered = sorted(sources, key=lambda label: (-len({t % period for t in sources[label]}), label))
    ranked = [frozenset(t % period for t in sources[label]) for label in ordered]
    count = len(ordered) - period + 1
    summary = []
    for mode, direction, rows, first in modes:
        if (len(rows) + first > count
                or [row["anchor_rank"] for row in rows] != list(range(first, first + len(rows)))):
            raise ValueError("Cover receipt skipped or repeated an anchor")
        checked = [check_row(row, ranked, period, cap, direction) for row in rows]
        complete = first + len(rows) == count and all(row["status"] == "EXHAUSTED" for row in rows)
        if receipt["status"] == "EXCLUDED_SPLIT" and not complete:
            raise ValueError("An exclusion depends on an incomplete cover")
        for row in rows:
            if row["status"] != "EXHAUSTED" or not row["supports"] or mutated_controls:
                continue
            mutations = [
                {**row, "cover": {**row["cover"], "masks_sha256": "0" * 64}},
                {**row, "supports": row["supports"] - 1},
                {**row, "finished_masks": row["finished_masks"] - 1},
            ]
            for bad in mutations:
                try:
                    check_row(bad, ranked, period, cap, direction)
                except ValueError:
                    mutated_controls.append(True)
                else:
                    raise ValueError("Independent cover audit accepted malformed proof data")
        summary.append({"mode": mode, "anchors": len(rows), "first_anchor": first,
                        "terminal_anchors": sum(row["status"] == "EXHAUSTED" for row in rows),
                        "visited_supports": sum(row["supports"] for row in rows),
                        "certified_completion_menu": sum(checked)})
    return summary


def check_partial_supports(ticks, center, partial):
    period, cap = 35, 19
    labels = sorted(ticks, key=lambda x: (-len({t % period for t in ticks[x]}), x))
    prefix_size = len(labels) - period + 1
    results = []
    for mode in ("first", "independent"):
        old = center[mode]["anchors"]
        rows = partial[mode]["anchors"]
        prefix = sum(row["status"] == "EXHAUSTED" for row in old)
        if (partial[mode]["retained_prefix"] != prefix or
                [row["anchor_rank"] for row in rows] != list(range(prefix, prefix + len(rows)))):
            raise ValueError("Partial-support proof omitted or repeated an anchor")
        exhausted = 0
        for index, row in enumerate(rows):
            anchor = row["anchor_rank"]
            if anchor >= prefix_size:
                raise ValueError("Partial-support proof exceeded the occupancy prefix")
            menu = completion(period, cap, {t % period for t in ticks[labels[anchor]]})
            rejected = row["rejected_supports"]
            if (row["support_menu"] != menu or not 0 <= rejected <= menu
                    or not 0 <= row["rejected_subtrees"] <= row["nodes"]):
                raise ValueError("Partial-support counts disagree with the literal support menu")
            if row["status"] == "EXHAUSTED":
                if rejected != menu:
                    raise ValueError("Partial-support exclusion has incomplete coverage")
                exhausted += 1
            elif index != len(rows) - 1:
                raise ValueError("A partial anchor precedes more checked anchors")
        frontier = prefix + exhausted
        if (partial[mode]["status"] == "EXHAUSTED") != (frontier == prefix_size):
            raise ValueError("Partial-support status contradicts the checked anchor coverage")
        if frontier < prefix_size and partial[mode].get("next_anchor_rank") != frontier:
            raise ValueError("Partial-support continuation frontier does not replay")
        results.append({"mode": mode, "retained": prefix, "additional": exhausted,
                        "next_anchor_rank": frontier})
    checked_prefix = min(row["next_anchor_rank"] for row in results)
    remaining = labels[checked_prefix:]
    return {"modes": results, "checked_prefix": checked_prefix, "universal_anchors": prefix_size,
            "remaining_ranks": list(range(checked_prefix, prefix_size)),
            "remaining_labels": remaining,
            "remaining_length35_member_upper_bound": comb(len(remaining), period)}


def main():
    start, begun = cpu(), time.monotonic()
    ticks, _, panels, frame_hash = frame()
    if len(ticks) != 82 or sum(map(len, panels)) != 906 or not all(
            any(tick % 2 for tick in demand) for demand in ticks.values()):
        raise ValueError("Short-cycle support or physical framing premise changed")

    late = read_json(RESULTS / "continued_ceiling18.json")
    center = read_json(RESULTS / "center_supports.json")
    partial = read_json(RESULTS / "partial_supports.json")
    if any(row["frame_sha256"] != frame_hash for row in (late, center, partial)):
        raise ValueError("Continuation uses a different physical frame")

    mutated_controls = []
    replay_late = check_searches(late, ticks,
                                 [("primary", 1, late["continued"], late["retained_complete_anchors"])],
                                 18, 37, mutated_controls)
    modes = [(mode, direction, center[mode]["anchors"], 0)
             for direction, mode in enumerate(("first", "independent"))
             if center[mode] is not None]
    replay_center = check_searches(center, ticks, modes, 19, 35, mutated_controls)

    reconciled = {}
    def capture(name, value):
        if name != "decision" or reconciled:
            raise ValueError("Unexpected reconciliation artifact")
        reconciled.update(value)
    final_audit.write_receipt = capture
    final_audit.main()
    if reconciled["frame_sha256"] != frame_hash:
        raise ValueError("Reconciled ledger uses an unexpected ciphertext frame")

    coverage = check_partial_supports(ticks, center, partial)
    allocation = reconciled["allocations"][2]
    if (abs(allocation["charged_cpu_seconds"] - partial["inherited_cpu_seconds"]) > 1e-7
            or allocation["charged_cpu_seconds"] + partial["cpu_seconds"] > CELL_SECONDS):
        raise ValueError("Partial support work does not fit the allocation's CPU ledger")
    allocation["charged_cpu_seconds"] += partial["cpu_seconds"]
    if partial["status"] == "EXCLUDED_SPLIT":
        if coverage["remaining_ranks"]:
            raise ValueError("Partial-support exhaustion did not cover all universal anchors")
        allocation.update(status="EXCLUDED_SPLIT", terminal={"mechanism": "partial_supports"})
        reconciled["independent_long_cycle_floors"]["35"] = 20
        reconciled["open_frontier"].remove([10, 19, 19])
        if not reconciled["open_frontier"]:
            reconciled["decision"] = "FLOOR_49"

    files = ("decision.json", "continued_ceiling18.json", "center_supports.json",
             "ceiling18_marginals.json", "marginal_frontier.json", "resumed_anchors.json",
             "boundary_replay.json", "batched_census.json", "partial_supports.json")
    pins = {name: sha256((RESULTS / name).read_bytes()).hexdigest() for name in files}
    reconciled.update(worker1_cover_audit={"late_37": replay_late, "center_35": replay_center,
                                          "partial_support_coverage": coverage,
                                          "corrupt_receipts_rejected": len(mutated_controls)},
                      input_receipt_sha256=pins, audit_cpu_seconds=cpu() - start,
                      audit_wall_seconds=time.monotonic() - begun, utc=prior.placement.stamp())
    write_receipt("decision_worker1", reconciled)
    print(reconciled["decision"], reconciled["open_frontier"], flush=True)


if __name__ == "__main__":
    main()
