"""Count labelled keys from all partial inverse rows relevant to a live path."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
import json
from math import comb, factorial, perm
from pathlib import Path
import resource
from time import process_time

from graph import READERS, classify, orbit_pairs, verify


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W244"
PRIOR = ROOT / "results/work/W225"
NOTE = ROOT / "notes/work/WORK_W244.md"
UNKNOWN_OUTSIDE = -1
SIZES = tuple(range(5, 13))
ORBIT_ORDER = orbit_pairs(7)


def load(path):
    return json.loads(path.read_bytes())


def write(name, result):
    body = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    assert len(body) < 1024**2
    with (OUT / name).open("xb") as output:
        output.write(body)


def canonical_patterns(length):
    patterns = [(0,)]
    for _ in range(length - 1):
        patterns = [prefix + (index,) for prefix in patterns for index in range(max(prefix) + 2)]
    return patterns


def transpose(site, pair):
    first, second = pair
    if site == first:
        return second
    if site == second:
        return first
    return site


def projections(domain, distinguished, fixed):
    if len(set(fixed.values())) != len(fixed):
        return
    free = tuple(site for site in domain if site not in fixed)

    def assign(index, row, available, wildcards):
        if index == len(free):
            yield row.copy(), wildcards
            return
        site = free[index]
        row[site] = UNKNOWN_OUTSIDE
        yield from assign(index + 1, row, available, wildcards + 1)
        for value in available:
            row[site] = value
            yield from assign(index + 1, row, tuple(x for x in available if x != value), wildcards)

    remaining = tuple(sorted(set(distinguished) - set(fixed.values())))
    yield from assign(0, fixed.copy(), remaining, 0)


def projected_lag(root, exits, maps):
    """Follow each root edge, then the forced singleton-reader path."""
    latest = 1
    for reader_index, reader in enumerate(READERS):
        if reader not in root:
            continue
        partner = root[0] if root[1] == reader else root[1]
        letter = reader_index
        seen = {(letter, partner)}
        lag = 2
        while maps[letter][partner] in READERS:
            letter, partner = READERS.index(maps[letter][partner]), exits[letter]
            state = (letter, partner)
            if state in seen:
                return None
            seen.add(state)
            lag += 1
        latest = max(latest, lag)
    return latest


def row_completion(n, partial, distinguished):
    """Choose any realization of the wildcards, then fill the unassigned inputs."""
    anonymous = iter(sorted(set(range(n)) - distinguished))
    row = {site: next(anonymous) if value == UNKNOWN_OUTSIDE else value for site, value in partial.items()}
    assert len(set(row.values())) == len(row)
    unused_sites = sorted(set(range(n)) - set(row))
    unused_values = sorted(set(range(n)) - set(row.values()))
    row.update(zip(unused_sites, unused_values))
    return tuple(row[i] for i in range(n))


def representative(n, pair, assignments):
    first, third = (row_completion(n, *data) for data in assignments)
    inverses = first, tuple(transpose(site, pair) for site in first), third
    return tuple(tuple(inverse.index(site) for site in range(n)) for inverse in inverses)


def min_size(num_outside, profile):
    special0, wild0, domain0, special2, wild2, domain2 = profile
    return max(5, 3 + num_outside, special0 + wild0, special2 + wild2, domain0, domain2)


def orbit_projections(root):
    outside = (1, 3, 5, 6)
    outside_start = root[0] not in READERS or root[1] not in READERS
    reader_set = set(READERS)
    grouped = Counter()
    earliest = {}
    for pattern in canonical_patterns(3 + outside_start):
        exits = tuple(outside[i] for i in pattern[-3:])
        distinct_exits = len(set(exits))
        num_outside = max(pattern) + 1
        relevant = set(root) | set(exits)
        domain0 = tuple(sorted(relevant | {READERS[0], READERS[1]}))
        domain2 = tuple(sorted(relevant | {READERS[2]}))
        required0 = {READERS[0]: exits[0], READERS[1]: transpose(exits[1], root)}
        required2 = {READERS[2]: exits[2]}
        named0 = reader_set | set(root) | set(required0.values())
        named2 = reader_set | {exits[2]}
        third_rows = list(projections(domain2, named2, required2))
        for row0, wild0 in projections(domain0, named0, required0):
            row1 = {site: transpose(value, root) for site, value in row0.items()}
            for row2, wild2 in third_rows:
                profile = len(named0), wild0, len(domain0), len(named2), wild2, len(domain2)
                lag = projected_lag(root, exits, (row0, row1, row2))
                label = str(lag) if lag is not None else "unbounded"
                grouped[num_outside, profile, distinct_exits, label] += 1
                n = min_size(num_outside, profile)
                key = (distinct_exits, label)
                if key not in earliest or n < earliest[key]["n"]:
                    actions = representative(n, root, ((row0, named0), (row2, named2)))
                    assert classify(actions)[0] == lag
                    earliest[key] = {"n": n, "actions": actions, "exits": exits}
    return grouped, earliest


@lru_cache(maxsize=None)
def weight(n, num_outside, profile, fixed_outside):
    if n < min_size(num_outside, profile):
        return 0
    s0, w0, d0, s2, w2, d2 = profile
    outside_permutations = perm(n - 3 - fixed_outside, num_outside - fixed_outside)
    return outside_permutations * perm(n - s0, w0) * factorial(n - d0) * perm(n - s2, w2) * factorial(n - d2)


def totals_by_size(n):
    """Closed count from the distinct constrained images of r0 and r1."""
    outside = n - 3
    rows2 = outside * factorial(n - 1)
    same = outside * (outside - 1) * factorial(n - 2) * rows2
    crossing = (outside * (outside - 1) + 1) * factorial(n - 2) * rows2
    return outside, same, crossing


def verify_maxima(earliest_by_orbit):
    max_cases = {}
    for root, earliest in earliest_by_orbit.items():
        for b in sorted({b for b, _ in earliest}):
            records = {int(label): case for (exits, label), case in earliest.items() if exits == b and label != "unbounded"}
            previous = 0
            for n in SIZES:
                lag = max((lag for lag, case in records.items() if case["n"] <= n), default=0)
                assert lag >= previous
                if lag == previous:
                    continue
                case = records[lag]
                actions = case["actions"]
                certified = verify(actions, pair_result=classify(actions))
                assert certified["last_lag"] == lag
                max_cases[f"{root}/{b}/N{n}"] = {**case, "certificate": certified}
                previous = lag
    return max_cases


def exact_counts():
    by_n = {n: {} for n in SIZES}
    minimum_size = {}
    earliest_by_orbit = {}
    group_counts = {}
    latest_size_where_projection_first_exists = 0
    for root in ORBIT_ORDER:
        if not set(root).intersection(READERS):
            for n in SIZES:
                by_n[n][str(root)] = {"all": {"1": totals_by_size(n)[1]}}
            continue

        grouped, earliest = orbit_projections(root)
        group_counts[str(root)] = {"projection_cells": len(grouped), "projection_pairs": sum(grouped.values())}
        latest_size_where_projection_first_exists = max(latest_size_where_projection_first_exists,
                                                        max(min_size(k, p) for k, p, _, _ in grouped))
        earliest_by_orbit[root] = earliest
        minimum_size[str(root)] = {f"{b}/{lag}": case["n"] for (b, lag), case in earliest.items()}
        for n in SIZES:
            partition = defaultdict(Counter)
            for (k, profile, b, label), count in grouped.items():
                fixed = int(len(set(root).intersection(READERS)) == 1)
                if multiplicity := weight(n, k, profile, fixed):
                    partition[str(b)][label] += count * multiplicity
                    partition["all"][label] += count * multiplicity
            by_n[n][str(root)] = partition

    assert latest_size_where_projection_first_exists <= SIZES[-1]
    labelled = {}
    for n, orbits in by_n.items():
        outside, same, crossing = totals_by_size(n)
        histogram = Counter()
        for root in ORBIT_ORDER:
            hits = len(set(root).intersection(READERS))
            scale = {0: comb(outside, 2), 1: outside, 2: 1}[hits]
            expected = crossing if hits == 1 else same
            assert sum(orbits[str(root)]["all"].values()) == expected
            for lag, count in orbits[str(root)]["all"].items():
                histogram[lag] += count * scale
        assert sum(histogram.values()) == same * (3 + comb(outside, 2)) + crossing * (3 * outside)
        labelled[n] = histogram

    archived = load(PRIOR / "CENSUS_N6_TRANSPOSITIONS.json")["data"]
    assert {f"1/{lag}": count for lag, count in labelled[6].items()} == archived["first_last_distribution"]
    canonical_n6 = sum(sum(orbit["all"].values()) for orbit in by_n[6].values())
    assert canonical_n6 == archived["counts"]["canonical_keys"]
    return {"counts": by_n, "labelled": labelled, "earliest": minimum_size, "groups": group_counts,
            "all_projection_types_available_at_n": latest_size_where_projection_first_exists,
            "maximum_certificates": verify_maxima(earliest_by_orbit)}


def followup_protocol():
    text = NOTE.read_text().split("## Follow-up 1", 1)[1].split("\n## Limits\n", 1)[0]
    dependencies = [ROOT / "scripts/work/W244" / name for name in ("quotient.py", "direct.cpp", "graph.py", "run.py")]
    dependencies += [OUT / "COMPLETE.json", OUT / "FREEZE.json", PRIOR / "CENSUS_N6_TRANSPOSITIONS.json"]
    return {
        "protocol_sha256": sha256(text.encode()).hexdigest(),
        "files_sha256": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in dependencies},
        "sizes": list(SIZES), "cpu_seconds": {"quotient": 420, "direct": 300},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "count", "compare"))
    parser.add_argument("utc", help="UTC time from date -u")
    args = parser.parse_args()
    started = process_time()
    freeze = "QUOTIENT_FREEZE.json"
    if args.stage == "freeze":
        write(freeze, {"utc": args.utc, "protocol": followup_protocol()})
        return

    assert load(OUT / freeze)["protocol"] == followup_protocol()
    if args.stage == "count":
        resource.setrlimit(resource.RLIMIT_CPU, (420, 420))
        results = exact_counts()
        write("QUOTIENT.json", {**results, "utc_start": args.utc, "cpu_seconds": process_time() - started})
        return

    direct = ROOT / "generated/work_W244/direct.json"
    raw_counts = json.loads(direct.read_text())
    quotient = load(OUT / "QUOTIENT.json")["counts"]
    assert set(raw_counts) == {"5", "6", "7"}
    rows = 0
    for n, orbits in raw_counts.items():
        assert set(orbits) == set(quotient[n])
        for orbit, histogram in orbits.items():
            assert histogram == quotient[n][orbit]["all"], (n, orbit, histogram, quotient[n][orbit])
            rows += 1
    write("DIRECT_REPLAY.json", {"utc": args.utc, "orbit_histograms_agree": rows, "raw_counts": raw_counts,
                                 "raw_sha256": sha256(direct.read_bytes()).hexdigest(),
                                 "direct_cpu": (ROOT / "generated/work_W244/direct_cpu.txt").read_text().strip()})


if __name__ == "__main__":
    main()
