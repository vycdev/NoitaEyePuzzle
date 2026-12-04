"""Check the exact denominator and certificates for the N9 lag-45+ band."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations
from math import comb, perm
from pathlib import Path
import resource
import subprocess
from time import process_time

from bounds import READER_SET, complete, inverse
from physical import READERS, certify, cycle_canonical, graph_from_decks
from run import GENERATED, OUT, denominator, freeze, payload, save
from two_sided import verify_bound


HEADER = "Follow-up 6 — Exhaust the high finite-lag band at N9"
N = 9
EXITS = (1, 3, 5)
OUTSIDERS = set(range(N)) - READER_SET
FREE_NAMES = sorted(OUTSIDERS - set(EXITS))


def normalized_orbits():
    groups = defaultdict(set)
    all_cycles = []
    for a, b, c in combinations(range(N), 3):
        for cycle in ((a, b, c), (a, c, b)):
            all_cycles.append(cycle)
            if not set(cycle) & READER_SET:
                continue
            members = set()
            for names in permutations(FREE_NAMES):
                change = dict(zip(FREE_NAMES, names))
                members.add(cycle_canonical(tuple(change.get(site, site) for site in cycle)))
            groups[min(members)].add(cycle)
    return groups, all_cycles


def forced_count(move):
    blocked = {site for site in OUTSIDERS if move[site] in OUTSIDERS}
    return comb(len(blocked), 2) - comb(len(blocked - set(EXITS)), 2)


def partner(move, cycle):
    backward = dict(zip(cycle, cycle[-1:] + cycle[:-1]))
    return tuple(backward.get(site, site) for site in move)


def expected_counts(cycle, third_counts):
    forward = dict(zip(cycle, cycle[1:] + cycle[:1]))
    second_anchor = forward.get(EXITS[1], EXITS[1])
    if second_anchor == EXITS[0]:
        return 0
    counts = Counter()
    for move in complete(N, {READERS[0]: EXITS[0], READERS[1]: second_anchor}):
        a, b = forced_count(move), forced_count(partner(move, cycle))
        counts[a, b] += 1
    return sum(count * ways for (a, b), count in counts.items() for c, ways in third_counts.items()
               if a + b + c <= 3 and sum(bool(k) for k in (a, b, c)) == 1)


def receipt(packet):
    groups, all_cycles = normalized_orbits()
    multiplicity = perm(len(OUTSIDERS), len(EXITS))
    third_counts = Counter(forced_count(move) for move in complete(N, {READERS[2]: EXITS[2]}))
    seen = {}
    outcomes = Counter()
    normalized = 0
    represented = 0
    certificates = {}
    with packet.open() as handle:
        for line in handle:
            kind, fork, weight, count, lag, p0, p2, at_45, at_46 = line.split()
            cycle = tuple(map(int, fork))
            weight, count, lag, at_45, at_46 = map(int, (weight, count, lag, at_45, at_46))
            assert kind == "root" and cycle in groups and fork not in seen and weight == len(groups[cycle])
            assert count == expected_counts(cycle, third_counts)
            normalized += count
            represented += weight * count * multiplicity
            outcomes.update({45: at_45 * weight * multiplicity, 46: at_46 * weight * multiplicity})
            assert (lag >= 45) == bool(at_45 or at_46)
            if lag:
                first, third = (tuple(map(int, p)) for p in (p0, p2))
                moves = first, partner(first, cycle), third
                assert tuple(move[reader] for reader, move in zip(READERS, moves)) == EXITS
                forced = list(map(forced_count, moves))
                assert sum(forced) <= 3 and sum(bool(v) for v in forced) == 1
                actions = tuple(inverse(move) for move in moves)
                root, graph = graph_from_decks(actions, cycle=cycle)
                witness = certify(actions, lag, root, graph)
                cap = verify_bound(actions, cycle, witness["longest_live"])["finite_lag_cap"]
                assert lag <= cap
                certificates[fork] = {"forced_by_action": forced, "two_sided_cap": cap, **witness}
            seen[fork] = {"normalized_keys_scanned": count, "weight": weight, "largest_lag": lag,
                          "lag_45": at_45, "lag_46": at_46}
    assert len(seen) == len(groups)
    max_lag = max(row["largest_lag"] for row in seen.values())
    return {"full_labelled_denominator": sum(denominator(N, cycle) for cycle in all_cycles),
            "exit_assignments": multiplicity, "normalized_orbit_keys_scanned": normalized,
            "labelled_keys_represented": represented, "labelled_high_band_counts": outcomes,
            "largest_verified_filtered_lag": max_lag,
            "high_band_global_upper": max((lag for lag, count in outcomes.items() if count), default=44),
            "orbits": seen, "maximum_certificates": {fork: row for fork, row in certificates.items() if
                                                       row["lag"] == max_lag}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 220)
    files = [Path(__file__), Path(__file__).with_name("high_band.cpp"), Path(__file__).with_name("bounds.py"),
             Path(__file__).with_name("two_sided.py")]
    protocol["followup_code"] = {path.name: sha256(path.read_bytes()).hexdigest() for path in files}
    if args.stage == "freeze":
        save("HIGH_BAND_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "HIGH_BAND_FREEZE.json")["protocol"] == protocol
    resource.setrlimit(resource.RLIMIT_CPU, (220, 220))
    parent_start = process_time()
    before_child = resource.getrusage(resource.RUSAGE_CHILDREN)
    path = GENERATED / "HIGH_N9.txt"
    with path.open("xb") as output:
        subprocess.run([GENERATED / "high_band"], stdout=output, check=True)
    after_child = resource.getrusage(resource.RUSAGE_CHILDREN)
    child_seconds = after_child.ru_utime + after_child.ru_stime - before_child.ru_utime - before_child.ru_stime
    result = receipt(path)
    cpu = process_time() - parent_start + child_seconds
    assert cpu <= 220
    save("HIGH_N9.json", {"utc_start": args.utc, "cpu_seconds": cpu, "census_cpu_seconds": child_seconds,
                          "packet_sha256": sha256(path.read_bytes()).hexdigest(), **result})


if __name__ == "__main__":
    main()
