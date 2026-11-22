"""Verify saved pooled-type witnesses without the solver or any puzzle input."""

from collections import Counter
import hashlib
from itertools import permutations
import json
from pathlib import Path
import sys


N = 83


def closed_sizes(n, arrows):
    successor = dict(arrows)
    assert len(successor) == len(arrows) == len(set(successor.values()))
    assert all(0 <= x < n and 0 <= y < n for x, y in arrows)
    seen, found = set(), []
    for src in successor:
        trail = {}
        cur = src
        while cur in successor and cur not in seen and cur not in trail:
            trail[cur] = len(trail)
            cur = successor[cur]
        if cur in trail:
            found.append(len(trail) - trail[cur])
        seen.update(trail)
    return sorted(found)


def check_arm(arm):
    arrows = [r["arrows"] for r in arm["observed_charts"]]
    counts = [closed_sizes(N, chart) for chart in arrows]
    mandatory = Counter(counts[0]) | Counter(counts[1])
    spare = N - sum(mandatory.elements())
    assert spare >= 0
    expected = sorted([*mandatory.elements(), *([spare] if spare else [])])
    result = arm["comparison"]
    assert result["min_type"] == expected
    witnesses = result["min_witnesses"]
    assert len(witnesses) == len(arrows) == 2
    for witness in witnesses:
        assert sorted(witness) == list(range(N))
        assert closed_sizes(N, list(enumerate(witness))) == expected

    def orientation(witness, chart):
        if all(witness[x] == y for x, y in chart):
            return 1
        if all(witness[y] == x for x, y in chart):
            return -1
        return 0

    mapping = None
    for order in permutations(range(2)):
        signs = [orientation(witnesses[k], chart) for k, chart in zip(order, arrows)]
        if all(signs):
            mapping = [{"saved_witness_index": k, "orientation": sign}
                       for k, sign in zip(order, signs)]
            break
    assert mapping is not None
    limits = [(len(sizes) + int(sum(sizes) < N), N - len(chart) + len(sizes))
              for sizes, chart in zip(counts, arrows)]
    assert sorted(map(tuple, result["individual_ranges"])) == sorted(limits)
    delta = len(expected) - max(lo for lo, _ in limits)
    assert delta >= 0
    return {"cycle_type": expected, "exact_min_cycles": len(expected),
            "individual_cycle_ranges": limits, "lower_increase": delta,
            "witness_order_and_orientation": mapping, "frozen_status": result["status"]}


def check_pilot(path):
    raw = path.read_bytes()
    pilot = json.loads(raw)
    rows = []
    for row in pilot["rows"]:
        assert row["matched_masks"]
        for a, b in zip(row["true"]["observed_charts"], row["control"]["observed_charts"]):
            assert all(a[key] == b[key] for key in ("i", "s", "j", "t", "n"))
            assert len(a["arrows"]) == len(b["arrows"])
            assert {x for x, _ in a["arrows"]} == {x for x, _ in b["arrows"]}
        rows.append({"seed": row["seed"], "law": row["law"],
                     "true": check_arm(row["true"]), "control": check_arm(row["control"]),
                     "control_full_types_differ":
                     len({tuple(t) for t in row["control"]["physical_relative_types"]}) == 2})
    return {"source": path.name, "source_sha256": hashlib.sha256(raw).hexdigest(),
            "scope": "Checks sealed pooled witnesses only. No new case, upper search, or gate regrade.",
            "rows": rows, "verified_feasible_per_arm": len(rows),
            "verified_minimum_tightenings": {
                arm: sum(r[arm]["lower_increase"] > 0 for r in rows) for arm in ("true", "control")},
            "controls_with_distinct_full_types": sum(r["control_full_types_differ"] for r in rows)}


if __name__ == "__main__":
    input_path = Path(sys.argv[1])
    print(json.dumps(check_pilot(input_path), indent=2, sort_keys=True))
