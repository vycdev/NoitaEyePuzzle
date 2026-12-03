"""Tail order null conditional on exact openings and per-body glyph counts."""
from __future__ import annotations

from collections import Counter
import json
import random

import followups
import slots


def shuffle_tail(body, rng, cap=1024):
    opening = sum(slots.WIDTHS)
    fixed = body[:opening]
    values = list(body[opening:])
    for attempt in range(1, cap + 1):
        rng.shuffle(values)
        if fixed[-1] != values[0] and all(x != y for x, y in zip(values, values[1:])):
            return fixed + bytes(values), attempt
    return None, cap


def match(record, rng):
    bodies = []
    attempts = []
    edits = 0
    prefix = sum(slots.WIDTHS)
    for old in map(bytes, record["bodies"]):
        new, calls = shuffle_tail(old, rng)
        attempts.append(calls)
        if new is None:
            return None, attempts, None
        assert Counter(old) == Counter(new) and old[:prefix] == new[:prefix]
        assert all(x != y for x, y in zip(new[prefix - 1:], new[prefix:]))
        edits += sum(x != y for x, y in zip(old, new))
        bodies.append(new)
    return slots.packet_record(record["proposal"], record["head"], bodies), attempts, edits


def main():
    parents = slots.load_packets("banks")["16"]
    parent_rows = json.loads((slots.RESULTS / "banks.json").read_text())["scores"]["16"]
    parent_rows = {r["proposal"]: r for r in parent_rows}
    rng = random.Random(840501)
    scores, packets, attempts, caps, edits = [], [], [], [], []
    paired_joint = Counter()
    for parent in parents:
        control, calls, changes = match(parent, rng)
        attempts.extend(calls)
        if control is None:
            caps.append(parent["proposal"])
            continue
        row = dict(slots.describe(control), lcp_depths=followups.depths(control))
        parent_row = parent_rows[parent["proposal"]]
        assert row["groups"] == [tuple(g) for g in parent_row["groups"]]
        assert row["adjacent_doubles"] == parent_row["adjacent_doubles"]
        assert {k for k in row["lcp_depths"] if k < 26} == {
            k for k in parent_row["lcp_depths"] if k < 26}
        paired_joint[int(parent_row["joint"]), int(row["joint"])] += 1
        scores.append(row)
        packets.append(control)
        edits.append(changes)

    arm = "histogram_matched"
    proposals = [{"inventory": slots.GLYPHS, "opening": row["opening"]} for row in scores]
    summary = slots.summarize(arm, proposals, scores)
    packet_file = slots.seal_packets("histogram_null", {arm: packets})
    receipt = {"seed": 840501, "parents": len(parents), "capped_parents": caps,
               "body_draws": sum(attempts), "max_body_draws": max(attempts),
               "min_tail_edits_per_packet": min(edits), "max_tail_edits_per_packet": max(edits),
               "paired_joint_counts": [[i, j, count] for (i, j), count in sorted(paired_joint.items())],
               "summary": {arm: summary}, "scores": {arm: scores}, "packets": packet_file}
    slots.save_json(slots.RESULTS / "histogram_null.json", receipt)
    print(json.dumps({k: v for k, v in receipt.items() if k != "scores"}, indent=2))


if __name__ == "__main__":
    main()
