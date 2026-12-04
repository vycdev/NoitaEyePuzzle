"""Freeze W260 inputs, run the finite census, and check its physical certificates."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations
import json
from math import comb, factorial
from pathlib import Path
import resource
import subprocess
from time import process_time

from physical import (
    READERS, ROOT, certify, cycle_canonical, graph_from_decks, forward_ranks,
    outside_renamings, relabel, saved_controls,
)


OWN = Path(__file__).resolve().parent
NOTE = ROOT / "notes/work/WORK_W260.md"
OUT = ROOT / "results/work/W260"
GENERATED = ROOT / "generated/work_W260"


def payload(path):
    return json.loads(path.read_text())


def save(name, value):
    data = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    assert len(data) < 1024**2
    with (OUT / name).open("xb") as output:
        output.write(data)


def section(header):
    return NOTE.read_text().split(f"\n## {header}\n", 1)[1].split("\n## ", 1)[0].strip()


def freeze(header, hard_cpu):
    w244 = ROOT / "scripts/work/W244"
    w225 = ROOT / "scripts/work/W225"
    files = [OWN / "run.py", OWN / "physical.py", OWN / "census.cpp",
             ROOT / "notes/work/WORK_W225.md", ROOT / "notes/work/WORK_W244.md",
             ROOT / "results/work/W244/CONTROLS.json", ROOT / "results/work/W244/TEMPLATES.json",
             w244 / "graph.py", w244 / "templates.py", w244 / "quotient.py",
             w225 / "horizons.py", w225 / "replay.py"]
    return {"protocol_sha256": sha256(section(header).encode()).hexdigest(), "cpu_budget": hard_cpu,
            "files": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in files}}


def orbit_menu(n):
    result = defaultdict(set)
    renamings = tuple(outside_renamings(n))
    for first, second, third in combinations(range(n), 3):
        for cycle in ((first, second, third), (first, third, second)):
            members = {cycle_canonical(tuple(names[site] for site in cycle)) for names in renamings}
            result[min(members)].update(members)
    assert sum(map(len, result.values())) == 2 * comb(n, 3)
    return dict(result)


def fixed_partner(row, cycle):
    values = list(row)
    for site, following in zip(cycle, cycle[1:] + cycle[:1]):
        values[site] = row[following]
    return tuple(values)


def denominator(n, cycle):
    outside = set(range(n)) - set(READERS)
    rotate = dict(zip(cycle, cycle[1:] + cycle[:1]))
    choices_second_exit = {rotate.get(site, site) for site in outside}
    exit_pairs = sum(first != second for first in outside for second in choices_second_exit)
    return exit_pairs * factorial(n - 2) * len(outside) * factorial(n - 1)


def key_order(n, cycle):
    outside = set(range(n)) - set(READERS)
    rows0, rows2 = {}, {}
    for row in permutations(range(n)):
        if row.index(READERS[0]) in outside:
            if fixed_partner(row, cycle).index(READERS[1]) in outside:
                rows0[row] = len(rows0)
        if row.index(READERS[2]) in outside:
            rows2[row] = len(rows2)
    return rows0, rows2


def canonical_key(cycle, actions, renamings):
    return min((cycle_canonical(tuple(names[site] for site in cycle)),
                relabel(actions[0], names), relabel(actions[2], names)) for names in renamings)


def read_census(path, n, labelled, quota):
    orbits = orbit_menu(n)
    cycle_weights = {member: 1 for members in orbits.values() for member in members} if labelled else {
        cycle: len(members) for cycle, members in orbits.items()}
    outside_names = tuple(outside_renamings(n))
    results = {}
    witnesses = {}
    labelled_histogram = Counter()
    direct_cases = Counter()
    conjugate_results = {}
    compared = 0
    checked_edges = 0
    cycle = None
    with path.open() as stream:
        for line in stream:
            kind, *fields = line.split()
            if kind == "cycle":
                assert cycle is None
                cycle = tuple(map(int, fields[0]))
                assert cycle in cycle_weights and cycle not in results
                rows0, rows2 = key_order(n, cycle)
                accepted = len(rows0) * len(rows2)
                assert accepted == denominator(n, cycle)
                compared_here = {}
                selected = {}
                maximum = 0
                previous_ordinal = 0
            elif kind == "key":
                ordinal, claimed_lag = map(int, fields[:2])
                row0, row2 = (tuple(map(int, row)) for row in fields[2:4])
                assert ordinal == rows0[row0] * len(rows2) + rows2[row2] + 1 > previous_ordinal
                previous_ordinal = ordinal
                actions = (row0, fixed_partner(row0, cycle), row2)
                packed = [tuple(map(int, row.split(","))) for row in fields[4:]]
                claimed_graph = {row[0]: row[1:] for row in packed}
                root, graph = graph_from_decks(actions, cycle=cycle)
                assert root == packed[0][0] and graph == claimed_graph
                lag, _, _, _ = forward_ranks(root, graph)
                assert lag == claimed_lag
                if labelled:
                    direct_cases[(cycle, lag)] += 1
                    canon = canonical_key(cycle, actions, outside_names)
                    assert conjugate_results.setdefault(canon, lag) == lag
                if lag > maximum or lag == 0 and 0 not in selected:
                    selected[lag] = certify(actions, lag, root, graph)
                    maximum = max(lag, maximum)
                compared_here[ordinal] = lag
                checked_edges += len(graph) * len(READERS)
            elif kind == "hist":
                weight, count = map(int, fields[:2])
                assert weight == cycle_weights[cycle] and count == accepted
                histogram = dict(tuple(map(int, item.split(","))) for item in fields[2:])
                assert sum(histogram.values()) == count
                assert set(range(1, count + 1 if quota == -1 else min(quota, count) + 1)) <= compared_here.keys()
                assert max(histogram) == maximum
                assert (0 in histogram) == (0 in selected)
                if labelled:
                    assert histogram == {lag: direct_cases[(cycle, lag)] for lag in histogram}
                labelled_histogram.update({lag: amount * weight for lag, amount in histogram.items()})
                label = "".join(map(str, cycle))
                results[label] = {"key_count": count, "weight": weight, "lag_counts": histogram,
                                  "physical_checks": len(compared_here)}
                selected = {lag: row for lag, row in selected.items() if lag in (0, maximum)}
                witnesses[label] = selected
                compared += len(compared_here)
                cycle = None
            else:
                raise ValueError(f"Unknown census record {kind}")
    assert cycle is None and len(results) == len(cycle_weights)
    if labelled:
        for members in orbits.values():
            assert all(results["".join(map(str, cycle))]["lag_counts"] ==
                       results["".join(map(str, min(members)))]["lag_counts"] for cycle in members)
    assert sum(labelled_histogram.values()) == sum(denominator(n, member) for group in orbits.values() for member in group)
    return {"n": n, "representatives": results, "labelled_counts": dict(labelled_histogram),
            "representative_count": sum(row["key_count"] for row in results.values()),
            "labelled_count": sum(labelled_histogram.values()), "physical_checks": compared,
            "physical_read_decisions": checked_edges, "conjugate_key_representatives": len(conjugate_results),
            "witnesses": witnesses}


def run(n, quota, utc, cap):
    labelled = n == 5
    packet = GENERATED / f"N{n}.txt"
    parent_start = process_time()
    child_start = resource.getrusage(resource.RUSAGE_CHILDREN)
    with packet.open("xb") as handle:
        subprocess.run([GENERATED / "census", str(n), "labelled" if labelled else "orbits", str(quota)],
                       stdout=handle, check=True)
    child_end = resource.getrusage(resource.RUSAGE_CHILDREN)
    child_seconds = child_end.ru_utime + child_end.ru_stime - child_start.ru_utime - child_start.ru_stime
    receipt = read_census(packet, n, labelled, quota)
    parent_seconds = process_time() - parent_start
    assert parent_seconds + child_seconds <= cap
    return {**receipt, "utc_start": utc, "cpu_seconds": parent_seconds + child_seconds,
            "census_cpu_seconds": child_seconds, "receipt_cpu_seconds": parent_seconds,
            "packet_sha256": sha256(packet.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "controls", "N5", "N6"))
    parser.add_argument("utc", help="Supply the current timestamp from date -u")
    args = parser.parse_args()
    protocol = freeze("Test as fixed before running", 1800)
    if args.stage == "freeze":
        save("FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "FREEZE.json")["protocol"] == protocol
    cap = 180 if args.stage == "N6" else 90
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    if args.stage == "controls":
        started = process_time()
        save("CONTROLS.json", {"utc_start": args.utc, "controls": saved_controls(),
                               "cpu_seconds": process_time() - started})
    else:
        assert (OUT / "CONTROLS.json").exists()
        n = int(args.stage[1:])
        save(f"{args.stage}.json", run(n, -1 if n == 5 else 128, args.utc, cap))


if __name__ == "__main__":
    main()
