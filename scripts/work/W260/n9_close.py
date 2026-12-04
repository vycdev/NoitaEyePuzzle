"""Verify the complete N9 finite bands from lag 42 through lag 44."""

import argparse
from collections import Counter
from hashlib import sha256
from math import perm
from pathlib import Path
import resource
import subprocess
from time import process_time

from bounds import complete, inverse
from high_band import EXITS, N, OUTSIDERS, forced_count, normalized_orbits, partner
from physical import READERS, certify, graph_from_decks
from run import GENERATED, OUT, denominator, freeze, payload, save
from two_sided import verify_bound


HEADER = "Follow-up 7 — Close the remaining N9 maximum gap"


def expected(cycle, thirds):
    rotate = dict(zip(cycle, cycle[1:] + cycle[:1]))
    other = rotate.get(EXITS[1], EXITS[1])
    if EXITS[0] == other:
        return 0
    pair_sums = Counter(forced_count(first) + forced_count(partner(first, cycle))
                        for first in complete(N, {READERS[0]: EXITS[0], READERS[1]: other}))
    return sum(count * tail_count for front, count in pair_sums.items() for tail, tail_count in thirds.items()
               if 0 < front + tail <= 6)


def read_packet(path):
    groups, all_cycles = normalized_orbits()
    multiplicity = perm(len(OUTSIDERS), len(EXITS))
    thirds = Counter(forced_count(third) for third in complete(N, {READERS[2]: EXITS[2]}))
    rows = {}
    counts = Counter({42: 0, 43: 0, 44: 0})
    witnesses = {}
    with path.open() as handle:
        for line in handle:
            kind, *items = line.split()
            if kind == "root":
                label = items[0]
                cycle = tuple(map(int, label))
                weight, scanned = map(int, items[1:])
                assert label not in rows and weight == len(groups[cycle]) and scanned == expected(cycle, thirds)
                rows[label] = {"weight": weight, "keys_scanned": scanned, "hits": {}}
            elif kind == "hit":
                lag, count = map(int, items[:2])
                assert 42 <= lag <= 44 and count > 0 and lag not in rows[label]["hits"]
                rows[label]["hits"][lag] = count
                counts[lag] += count * weight * multiplicity
                first, third = (tuple(map(int, item)) for item in items[2:])
                moves = first, partner(first, cycle), third
                assert tuple(move[reader] for reader, move in zip(READERS, moves)) == EXITS
                assert 0 < sum(map(forced_count, moves)) <= 6
                actions = tuple(inverse(move) for move in moves)
                root, graph = graph_from_decks(actions, cycle=cycle)
                proof = certify(actions, lag, root, graph)
                bound = verify_bound(actions, cycle, proof["longest_live"])
                witnesses[label, lag] = {**proof, "two_sided_cap": bound["finite_lag_cap"]}
            else:
                raise ValueError(f"Unknown record {kind}")
    assert len(rows) == len(groups)
    highest = max((lag for lag, count in counts.items() if count), default=41)
    prior = payload(OUT / "HIGH_N9.json")
    assert highest <= prior["high_band_global_upper"] and prior["largest_verified_filtered_lag"] == 41
    if highest == 41:
        assert prior["maximum_certificates"]
    full = sum(denominator(N, word) for word in all_cycles)
    assert full == prior["full_labelled_denominator"]
    return {"full_labelled_denominator": full, "orbits": rows, "exact_n9_finite_maximum": highest,
            "normalized_keys_scanned": sum(row["keys_scanned"] for row in rows.values()),
            "labelled_keys_represented": multiplicity * sum(row["keys_scanned"] * row["weight"] for row in rows.values()),
            "exact_labelled_band_counts": counts,
            "maximum_certificates": {label: row for (label, lag), row in witnesses.items() if lag == highest}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 300)
    paths = [Path(__file__), Path(__file__).with_name("n9_close.cpp"), Path(__file__).with_name("high_band.py"),
             OUT / "HIGH_N9.json"]
    protocol["followup_code_and_inputs"] = {path.name: sha256(path.read_bytes()).hexdigest() for path in paths}
    if args.stage == "freeze":
        save("N9_CLOSE_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "N9_CLOSE_FREEZE.json")["protocol"] == protocol
    resource.setrlimit(resource.RLIMIT_CPU, (300, 300))
    start = process_time()
    before_child = resource.getrusage(resource.RUSAGE_CHILDREN)
    path = GENERATED / "N9_CLOSE.txt"
    with path.open("xb") as output:
        subprocess.run([GENERATED / "n9_close"], stdout=output, check=True)
    after_child = resource.getrusage(resource.RUSAGE_CHILDREN)
    child_seconds = after_child.ru_utime + after_child.ru_stime - before_child.ru_utime - before_child.ru_stime
    result = read_packet(path)
    cpu = process_time() - start + child_seconds
    assert cpu <= 300
    save("N9_CLOSE.json", {"utc_start": args.utc, "cpu_seconds": cpu, "census_cpu_seconds": child_seconds,
                           "packet_sha256": sha256(path.read_bytes()).hexdigest(), **result})


if __name__ == "__main__":
    main()
