"""Count every completion of a frozen three-mark pair-route template."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations
from math import factorial
from pathlib import Path
import resource
import subprocess
from time import process_time

from bounds import complete, inverse
from construct import actions_of, key_of
from physical import READERS, certify, graph_from_decks, relabel
from run import GENERATED, OUT, freeze, payload, save, section
from two_sided import verify_bound


HEADER = "Follow-up 10 — Exhaust free completions of three selected pair-route templates"


def template(source):
    row = payload(OUT / "CONSTRUCT.json")["results"]["sizes"][str(source)]["witness"]
    cycle, _, _ = key_of(row["cycle"], row["actions"])
    moves = actions_of(key_of(cycle, row["actions"]))
    exits = tuple(move[reader] for reader, move in zip(READERS, moves))
    assert len(set(exits)) == 3
    first = {site: moves[0][site] for site in (*exits, *READERS[:2])}
    third = {site: moves[2][site] for site in (*exits, READERS[2])}
    return cycle, exits, first, third


def name_permutations(n, anonymous):
    for order in permutations(anonymous):
        names = list(range(n))
        for old, new in zip(anonymous, order):
            names[old] = new
        yield names


def segment_signature(row, fixed_sites):
    unnamed = set(range(len(row))) - set(fixed_sites)
    chains = []
    for start in sorted(fixed_sites):
        target = row[start]
        steps = 0
        while target not in fixed_sites:
            unnamed.remove(target)
            target = row[target]
            steps += 1
        chains.append((target, steps))
    cycles = []
    while unnamed:
        start = min(unnamed)
        target = row[start]
        length = 1
        unnamed.remove(start)
        while target != start:
            unnamed.remove(target)
            target = row[target]
            length += 1
        cycles.append(length)
    return tuple(chains), tuple(sorted(cycles))


def representative_rows(n, first, third, cycle):
    fixed_sites = set(READERS) | set(cycle) | first.keys() | third.keys() | set(first.values()) | set(third.values())
    free_sites = sorted(set(range(n)) - fixed_sites)
    names = tuple(name_permutations(n, free_sites))
    remaining = set(complete(n, first))
    assert len(remaining) == factorial(n - len(first))
    reps = {}
    by_signature = {}
    sig_counts = Counter()
    for row in sorted(remaining):
        signature = segment_signature(row, fixed_sites)
        by_signature.setdefault(signature, row)
        sig_counts[signature] += 1
        if row not in remaining:
            continue
        orbit = {relabel(row, renaming) for renaming in names}
        assert min(orbit) == row and orbit <= remaining
        remaining.difference_update(orbit)
        reps[row] = len(orbit)
    assert not remaining
    assert reps == {representative: sig_counts[key] for key, representative in by_signature.items()}
    return reps, free_sites


def rank_completion(row, fixed):
    unused = sorted(set(range(len(row))) - set(fixed.values()))
    index = 0
    for site, value in enumerate(row):
        if site in fixed:
            assert fixed[site] == value
            continue
        smaller = unused.index(value)
        unused.pop(smaller)
        index += smaller * factorial(len(unused))
    assert not unused
    return index


def parse(packet, cycle, exits, first, third, reps):
    second_undo = dict(zip(cycle, cycle[-1:] + cycle[:-1]))
    ranks0 = {row: index for index, row in enumerate(reps)}
    n = len(next(iter(reps)))
    n_third = factorial(n - len(third))
    selections = {}
    seen_ordinals = set()
    peak = 0
    histogram = {}
    checked = 0
    with packet.open() as handle:
        for line in handle:
            label, *fields = line.split()
            if label == "hist":
                assert not histogram
                counted, weighted = map(int, fields[:2])
                assert counted == len(ranks0) * n_third
                assert weighted == sum(reps.values()) * n_third == factorial(n - len(first)) * n_third
                histogram = dict(tuple(map(int, cell.split(","))) for cell in fields[2:])
                assert sum(histogram.values()) == weighted
                continue
            assert label == "key" and not histogram
            ordinal, lag = map(int, fields[:2])
            p0 = tuple(map(int, fields[2:2 + n]))
            p2 = tuple(map(int, fields[2 + n:2 + 2 * n]))
            assert ordinal == ranks0[p0] * n_third + rank_completion(p2, third) + 1
            assert ordinal not in seen_ordinals
            seen_ordinals.add(ordinal)
            p1 = tuple(second_undo.get(site, site) for site in p0)
            assert tuple(move[reader] for reader, move in zip(READERS, (p0, p1, p2))) == exits
            actions = (inverse(p0), inverse(p1), inverse(p2))
            claimed_rows = [tuple(map(int, row.split(","))) for row in fields[2 + 2 * n:]]
            claimed_graph = {row[0]: row[1:] for row in claimed_rows}
            root, graph = graph_from_decks(actions, cycle=cycle)
            assert root == claimed_rows[0][0] and graph == claimed_graph
            checked += 1
            proof = certify(actions, lag, root, graph)
            if lag > peak or not lag and 0 not in selections:
                peak = max(peak, lag)
                if lag:
                    proof["bound"] = verify_bound(actions, cycle, proof["longest_live"])
                selections[lag] = proof
    assert set(range(1, 129)) <= seen_ordinals
    assert peak == max(histogram) and (0 in selections) == (0 in histogram)
    return {"labelled_counts": histogram, "labelled_keys": weighted, "representative_keys": counted,
            "physical_cases": checked, "maximum": peak, "witnesses": {lag: row for lag, row in selections.items()
                                                                        if lag in (0, peak)}}


def children_seconds():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return children.ru_utime + children.ru_stime


def run(n, cap):
    stage_start = process_time() + children_seconds()
    for source in (12, 10, 8):
        utc = subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
        parent_start = process_time()
        child_start = children_seconds()
        cycle, exits, first, third = template(source)
        reps, names = representative_rows(n, first, third, cycle)
        matrix = GENERATED / f"TEMPLATE_N{n}_S{source}_MENU.txt"
        with matrix.open("x") as handle:
            print(n, *cycle, file=handle)
            print(*(third.get(site, -1) for site in range(n)), file=handle)
            for row, weight in reps.items():
                print(weight, *row, file=handle)
        remaining = int(cap - (process_time() + children_seconds() - stage_start))
        assert remaining > 0

        def limit_child():
            resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))

        packet = GENERATED / f"TEMPLATE_N{n}_S{source}.txt"
        with matrix.open() as search_menu, packet.open("x") as handle:
            subprocess.run([GENERATED / "templates"], stdin=search_menu, stdout=handle,
                           check=True, preexec_fn=limit_child)
        result = parse(packet, cycle, exits, first, third, reps)
        cpu = process_time() - parent_start + children_seconds() - child_start
        assert process_time() + children_seconds() - stage_start <= cap
        save(f"TEMPLATE_N{n}_S{source}.json", {"utc_start": utc, "cpu_seconds": cpu, "cycle": cycle,
                                              "exits": exits, "first_partial": first, "third_partial": third,
                                              "anonymous_sites": names, "first_row_orbits": len(reps),
                                              "source_size": source, "size": n, **result,
                                              "packet_sha256": sha256(packet.read_bytes()).hexdigest()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "N12", "N13"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 380)
    paths = [Path(__file__), Path(__file__).with_name("templates.cpp"), OUT / "CONSTRUCT.json"]
    protocol["followup_code_and_inputs"] = {p.name: sha256(p.read_bytes()).hexdigest() for p in paths}
    if args.stage == "freeze":
        save("TEMPLATE_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "TEMPLATE_FREEZE.json")["protocol"] == protocol
    n = int(args.stage[1:])
    cap = 115 if n == 12 else 265
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    run(n, cap)


if __name__ == "__main__":
    main()
