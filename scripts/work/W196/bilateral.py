"""Check paired separator deletion and certify the one-edit frontier."""

from collections import Counter
import hashlib
import json
from time import perf_counter

from geometry import cap_prefix, compatibility, geometry
from pair_menu import dictionaries
from screen import HOLD, OUTPUT, ROOT, read_eyes, write_receipt


WIDTHS = (8, 16)
ALLOWANCES = (0, 1, None)


def frontier(bodies, rows):
    probes = []
    prunable = True
    max_length = max(map(len, bodies.values()))
    for row, pair, bounds, direction, forward, inverse, flanks, _ in geometry(bodies, rows, max_length):
        baseline, blocker = compatibility(*flanks, forward, inverse)
        if baseline or blocker[0] != "conflict":
            prunable = False
        for side, (panel, _, _) in enumerate(bounds):
            if panel not in HOLD or not flanks[side]:
                continue
            first = flanks[side][0]
            remaining = list(flanks)
            remaining[side] = flanks[side][1:]
            fixed, stop = compatibility(*remaining, forward, inverse)
            probes.append({
                "row": row, "panels": pair, "panel": panel, "direction": direction,
                "index": first[0], "glyph": first[1], "unaltered_stop": blocker,
                "unaltered_prefix_length": len(baseline), "continuation": fixed, "termination": stop,
            })
    return {
        "first_pair_obstructs_every_row_side": prunable, "candidate_count": len(probes),
        "max_compatible": max(len(item["continuation"]) for item in probes),
        "max_inherited": max((item["continuation"][-1][-2] if item["continuation"] else 0)
                             for item in probes),
        "frontier": probes,
    }


def trigger(bodies, bounds, indices, menu):
    first, second = bounds[0][0], bounds[1][0]
    i, j = indices
    left, right = bodies[first], bodies[second]
    marker = left[i]
    if marker != right[j] or marker not in menu or min(i, j) < 24:
        return None
    if tuple(left[i + 1:i + 3]) not in menu[marker] or tuple(right[j + 1:j + 3]) not in menu[marker]:
        return None
    return marker


def scan(bodies, rows, menu=None, witnesses=False):
    reports = []
    found = []
    for width in WIDTHS:
        for allowance in ALLOWANCES:
            reports.append({
                "width": width, "cap": allowance,
                "synchronous_trials": 0, "all_trials": 0, "synchronous_wins": 0, "all_wins": 0,
                "synchronous_pairs": set(), "all_pairs": set(),
                "synchronous_sites": set(), "all_sites": set(),
            })
        stats = reports[-len(ALLOWANCES):]
        for row, panels, bounds, direction, forward, inverse, ends, _ in geometry(bodies, rows, width):
            steps, blocker = compatibility(*ends, forward, inverse)
            baseline = {a: cap_prefix(steps, blocker, a)[0] for a in ALLOWANCES}
            paths = [tuple(end[:i] + end[i + 1:] for i in range(len(end))) for end in ends]
            for i, (pos, _) in enumerate(ends[0]):
                for j, (other_pos, _) in enumerate(ends[1]):
                    synchronous = i == j
                    for stat in stats:
                        stat["all_trials"] += 1
                        stat["synchronous_trials"] += synchronous
                    latest = max(i, j)
                    if min(len(paths[0][i]), len(paths[1][j])) < latest + 2:
                        continue
                    if not steps and i and j:
                        # The unedited first pair already conflicts with the registered chart.
                        continue
                    fixed, stop = compatibility(paths[0][i], paths[1][j], forward, inverse)
                    for stat in stats:
                        cap = stat["cap"]
                        n, _ = cap_prefix(fixed, stop, cap)
                        if n < max(latest + 2, baseline[cap] + 2):
                            continue
                        after = {(a, b) for _, _, a, b, _, _ in fixed[latest:n] if forward.get(a) == b}
                        if len(after) < 2:
                            continue
                        locations = tuple(sorted(zip((bounds[0][0], bounds[1][0]), (pos, other_pos))))
                        stat["all_pairs"].add(panels)
                        stat["all_sites"].add(locations)
                        stat["all_wins"] += 1
                        if synchronous:
                            stat["synchronous_pairs"].add(panels)
                            stat["synchronous_sites"].add(locations)
                            stat["synchronous_wins"] += 1
                        if witnesses:
                            fitted = trigger(bodies, bounds, (pos, other_pos), menu or {})
                            found.append({
                                "row": row, "panels": panels, "direction": direction, "masks": locations,
                                "width": width, "cap": cap, "synchronous": synchronous,
                                "later_registered_arrows": sorted(after), "extension": fixed[:n],
                                "dictionary_match": fitted,
                            })
    for row in reports:
        for key in ("synchronous_pairs", "all_pairs", "synchronous_sites", "all_sites"):
            row[key] = sorted(row[key])
    stat = max(max(len(row["synchronous_pairs"]), len(row["all_pairs"])) for row in reports)
    return {"stats": reports, "witnesses": found, "max_pairs": stat}


def main():
    begun = perf_counter()
    bodies, rows = read_eyes()
    main_receipt = json.loads((OUTPUT / "eye.json").read_text())
    geometry_receipt = json.loads((OUTPUT / "geometry.json").read_text())
    data = geometry_receipt["bulk"]
    path = ROOT / data["path"]
    bulk = path.read_bytes()
    assert len(bulk) == data["bytes"] and hashlib.sha256(bulk).hexdigest() == data["sha256"]
    menu = dictionaries(main_receipt["training"]["menu"])
    horizon = frontier(bodies, rows[5:])
    observation = scan(bodies, rows[8:], menu, True)
    null_totals = Counter()
    for line in bulk.splitlines():
        sample = json.loads(line)
        observed_bodies = {**bodies, **sample["bodies"]}
        result = scan(observed_bodies, rows[8:])
        null_totals[result["max_pairs"]] += 1
    assert len(bulk.splitlines()) == 399
    tail = [1 + sum(n for k, n in null_totals.items() if k >= observation["max_pairs"]), 400]
    receipt = {
        "frontier": horizon, "bilateral": observation, "null_totals": sorted(null_totals.items()),
        "tail": tail, "dictionary_matches": sum(row["dictionary_match"] is not None
                                                for row in observation["witnesses"]),
        "primary_dictionary_matches": sum(row["dictionary_match"] == main_receipt["training"]["marker"]
                                          for row in observation["witnesses"]),
        "null_input": data,
    }
    write_receipt("bilateral.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in ("frontier", "bilateral")}))
    print(json.dumps({
        "frontier": {k: v for k, v in horizon.items() if k != "frontier"},
        "bilateral": {**observation, "witnesses": len(observation["witnesses"])},
        "seconds": perf_counter() - begun,
    }))


if __name__ == "__main__":
    main()
