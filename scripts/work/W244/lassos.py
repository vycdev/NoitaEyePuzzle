"""Bound and replay cyclic supports and a connected family attaining lag 11."""

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import resource
from time import process_time

from graph import READERS, classify, physical_graph, trace, verify
from quotient import (
    NOTE, ORBIT_ORDER, OUT, PRIOR, ROOT, SIZES, canonical_patterns, load, min_size,
    projections, representative, transpose, weight, write,
)


def projected_cycles(root, exits, maps):
    paths = []
    for letter, site in enumerate(READERS):
        if site not in root:
            continue
        partner = root[0] if root[1] == site else root[1]
        state = letter, partner
        history = []
        starts = {}
        while state not in starts:
            starts[state] = len(history)
            letter, partner = state
            history.append(str(letter))
            target = maps[letter][partner]
            if target not in READERS:
                break
            state = READERS.index(target), exits[letter]
        else:
            boundary = starts[state]
            paths.append(("".join(history[:boundary]), "".join(history[boundary:])))
    return tuple(paths)


def concrete_cycles(initial, graph):
    paths = []

    def walk(state, prefix, seen):
        if state in seen:
            boundary = seen[state]
            paths.append((prefix[:boundary], prefix[boundary:]))
            return
        following = {**seen, state: len(prefix)}
        for letter, target in graph[state]:
            walk(target, prefix + str(letter), following)

    walk(initial, "", {})
    return tuple(paths)


def verified_lassos(actions, expected):
    initial, graph = physical_graph(actions, (0, 1))
    assert concrete_cycles(initial, graph) == expected
    result = verify(actions, pair_result=classify(actions))
    assert result["last_lag"] is None
    for stem, loop in expected:
        laps = [trace(actions, (0, 1), stem + loop * k + "0") for k in range(3)]
        assert all(a != b for row in laps for a, b in row["emissions"][:-1])
        assert all(row["support_before_last"] == laps[0]["support_before_last"] for row in laps)
    return {"cycle_words": expected, "certificate": result}


def orbit_cycles(root):
    outside = (1, 3, 5, 6)
    fixed_outside = 2 - len(set(root).intersection(READERS))
    specs = Counter()
    best = {}
    for pattern in canonical_patterns(3 + fixed_outside):
        exits = tuple(outside[i] for i in pattern[-3:])
        anchor_count = len(set(exits))
        outside_count = max(pattern) + 1
        active = set(root) | set(exits)
        domain0 = tuple(sorted(active | {READERS[0], READERS[1]}))
        domain2 = tuple(sorted(active | {READERS[2]}))
        fixed0 = {READERS[0]: exits[0], READERS[1]: transpose(exits[1], root)}
        fixed2 = {READERS[2]: exits[2]}
        marked0 = set(READERS) | set(root) | set(fixed0.values())
        marked2 = set(READERS) | {exits[2]}
        third_rows = list(projections(domain2, marked2, fixed2))
        for row0, wild0 in projections(domain0, marked0, fixed0):
            row1 = {site: transpose(value, root) for site, value in row0.items()}
            for row2, wild2 in third_rows:
                cycles = projected_cycles(root, exits, (row0, row1, row2))
                if not cycles:
                    continue
                profile = len(marked0), wild0, len(domain0), len(marked2), wild2, len(domain2)
                specs[outside_count, profile] += 1
                n = min_size(outside_count, profile)
                for stem, loop in cycles:
                    if anchor_count == 3:
                        assert len(stem) == 0 and len(loop) <= 8
                    else:
                        assert len(loop) <= 3 * anchor_count and len(stem + loop) <= 3 * anchor_count + 1
                    metrics = {"stem": len(stem), "period": len(loop), "first_repeat": len(stem + loop)}
                    for metric, value in metrics.items():
                        key = f"{anchor_count}/{metric}"
                        old = best.get(key)
                        if old is not None and (value, -n) <= (old["value"], -old["n"]):
                            continue
                        actions = representative(n, root, ((row0, marked0), (row2, marked2)))
                        best[key] = {"value": value, "n": n, "stem": stem, "loop": loop,
                                     **verified_lassos(actions, cycles)}
    return specs, best


def exact_cycle_controls():
    exact = load(OUT / "QUOTIENT.json")["counts"]
    best = {}
    checked = 0
    for root in ORBIT_ORDER:
        hits = len(set(root).intersection(READERS))
        if not hits:
            assert all(exact[str(n)][str(root)]["all"].get("unbounded", 0) == 0 for n in SIZES)
            continue
        specs, records = orbit_cycles(root)
        best[str(root)] = records
        for n in SIZES:
            counted = sum(count * weight(n, outside, profile, 2 - hits) for (outside, profile), count in specs.items())
            assert counted == exact[str(n)][str(root)]["all"].get("unbounded", 0)
            checked += 1
    assert max(case["value"] for orbit in best.values() for key, case in orbit.items() if key.endswith("/period")) <= 8
    return {"histogram_cells_checked": checked + len(SIZES), "by_orbit": best}


def insert_before_value(row, value):
    at = row.index(value)
    enlarged = list(row) + [value]
    enlarged[at] = len(row)
    return tuple(enlarged)


def full_cycle(row):
    site = row[0]
    length = 1
    while site != 0:
        site = row[site]
        length += 1
        assert length <= len(row)
    return length


def coalesced_graph(actions):
    _, initial, graph, _ = classify(actions)
    return initial, {state: [(letter, target if graph[target] else ()) for letter, target in edges]
                     for state, edges in graph.items() if edges}


def connected_family():
    archive = load(PRIOR / "CENSUS_N6_TRANSPOSITIONS.json")["data"]["latest_return"]
    actions = tuple(map(tuple, archive["actions"]))
    reference = coalesced_graph(actions)
    rows = []
    for n in range(6, 49):
        certified = verify(actions, pair_result=classify(actions))
        assert certified["last_lag"] == 11 and coalesced_graph(actions) == reference
        assert full_cycle(actions[1]) == n
        assert certified["longest_live"] == "2110012022"
        rows.append({"n": n, "fork_action_1_cycle_length": n, "edge_graph_equal": True})
        if n == 48:
            return {"checks": rows, "largest_certificate": certified}
        actions = tuple(insert_before_value(row, site) for row, site in zip(actions, (4, 4, 0)))
    raise AssertionError("connected family did not reach N48")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("utc", help="UTC time from date -u")
    args = parser.parse_args()
    started = process_time()
    section = NOTE.read_text().split("### Follow-up 3", 1)[1].split("\n## Follow-up 2", 1)[0]
    paths = (Path(__file__), ROOT / "scripts/work/W244/graph.py", ROOT / "scripts/work/W244/quotient.py",
             OUT / "QUOTIENT.json", OUT / "TEMPLATES.json", PRIOR / "CENSUS_N6_TRANSPOSITIONS.json")
    protocol = {"section_sha256": sha256(section.encode()).hexdigest(), "cpu_seconds": 90,
                "files": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in paths}}
    freeze = "LASSOS_FREEZE.json"
    if args.stage == "freeze":
        write(freeze, {"utc": args.utc, "protocol": protocol})
        return
    assert load(OUT / freeze)["protocol"] == protocol
    resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
    cyclic = exact_cycle_controls()
    family = connected_family()
    write("LASSOS.json", {"cycles": cyclic, "connected_family": family, "utc_start": args.utc,
                          "cpu_seconds": process_time() - started})


if __name__ == "__main__":
    main()
