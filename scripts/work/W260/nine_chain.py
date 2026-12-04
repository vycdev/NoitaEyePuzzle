"""Classify exact nine-node canonical pair chains and exhaust their small completions."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations, product
from math import factorial, perm
from pathlib import Path
import resource
from time import process_time

from bounds import READER_SET, complete, inverse, pair_heights
from construct import rank_key
from physical import READERS, certify, cycle_canonical, graph_from_decks
from run import OUT, freeze, payload, save
from two_sided import chain_capacity, partitions


HEADER = "Follow-up 13 — Classify the only pair diagrams that can exceed lag 69"
EXITS = (1, 3, 5)


def canonical_maps(rows):
    maps = []
    holes = []
    for c, row in enumerate(rows):
        missing = READER_SET - set(row)
        mapping = []
        for d, value in enumerate(row):
            if value not in READER_SET:
                assert len(missing) == 1
                value, = missing
                holes.append((c, d))
            mapping.append(READERS.index(value))
        assert len(set(mapping)) == 3
        maps.append(mapping)
    cut, = holes
    orbit = {cut}
    active, previous = cut
    while True:
        active, previous = maps[active][previous], active
        at = active, previous
        if at in orbit:
            break
        orbit.add(at)
    assert at == cut
    return cut, len(orbit)


def legal_partial(n, cycle, outside, first_images, third_images):
    forward = dict(zip(cycle, cycle[1:] + cycle[:1]))
    backward = dict(zip(cycle, cycle[-1:] + cycle[:-1]))
    first = dict(zip(EXITS, first_images))
    first[READERS[0]] = EXITS[0]
    first[READERS[1]] = forward.get(EXITS[1], EXITS[1])
    third = dict(zip(EXITS, third_images))
    third[READERS[2]] = EXITS[2]
    if len(set(first.values())) < len(first) or len(set(third.values())) < len(third):
        return None
    second_images = tuple(backward.get(site, site) for site in first_images)
    cut, length = canonical_maps((first_images, second_images, third_images))
    if length != 9:
        return None
    assert set(first) <= set(range(n)) and set(third) <= set(range(n))
    assert {EXITS[0], EXITS[1], EXITS[2]} <= outside
    return cut, first, third


def shape_candidates(n):
    outside = set(range(n)) - READER_SET
    for abc in combinations(range(n), 3):
        a, b, c = abc
        readers_in_fork = len(set(abc) & READER_SET)
        if readers_in_fork == 0:
            continue
        for cycle in ((a, b, c), (a, c, b)):
            forward = dict(zip(cycle, cycle[1:] + cycle[:1]))
            if readers_in_fork == 3:
                for x in outside - {EXITS[2]}:
                    for missing in READERS:
                        other_rows = sorted((READER_SET - {missing}) | {x})
                        for first, third in product(permutations(READERS), permutations(other_rows)):
                            fixed = legal_partial(n, cycle, outside, first, third)
                            if fixed is not None:
                                assert fixed[0][0] == 2
                                yield cycle, fixed
            else:
                shifted = tuple(sorted(forward.get(reader, reader) for reader in READERS))
                for pattern, expected_cut in ((READERS, 1), (shifted, 0)):
                    for first, third in product(permutations(pattern), permutations(READERS)):
                        fixed = legal_partial(n, cycle, outside, first, third)
                        if fixed is not None:
                            assert fixed[0][0] == expected_cut
                            yield cycle, fixed


def compact_shapes(n):
    native = sorted(set(range(n)) - READER_SET - set(EXITS))
    lex = {}
    for cycle, (cut, first, third) in shape_candidates(n):
        images = set()
        for choices in permutations(native):
            names = list(range(n))
            for old, new in zip(native, choices):
                names[old] = new
            label = cycle_canonical(tuple(names[site] for site in cycle))
            partial0 = tuple(sorted((names[site], names[value]) for site, value in first.items()))
            partial2 = tuple(sorted((names[site], names[value]) for site, value in third.items()))
            images.add((label, cut, partial0, partial2))
        representative = min(images)
        lex[representative] = len(images)
    return lex


def physical_record(cycle, moves, lag):
    actions = tuple(inverse(move) for move in moves)
    root, graph = graph_from_decks(actions, cycle=cycle)
    return certify(actions, lag, root, graph)


def run(n):
    templates = compact_shapes(n)
    assert templates.keys() == compact_shapes(8).keys()
    histograms = defaultdict(Counter)
    attestations = {}
    rows = Counter()
    native_count = 0
    labelled_count = 0
    emitted_checks = 0
    name_count = 0
    for (cycle, cut, partial0, partial2), weight in sorted(templates.items()):
        named = set(cycle) | READER_SET | set(EXITS)
        named.update(site for item in (partial0, partial2) for pair in item for site in pair)
        name_count = max(name_count, len(named))
        cut_row, _ = cut
        middle = dict(zip(cycle, cycle[-1:] + cycle[:-1]))
        third_rows = tuple(complete(n, dict(partial2)))
        for first in complete(n, dict(partial0)):
            second = tuple(middle.get(value, value) for value in first)
            for third in third_rows:
                moves = first, second, third
                lag = rank_key((cycle, first, third), moves)
                if native_count == 0 or rows[(cycle, cut, partial0, partial2)] == 0:
                    assert tuple(move[reader] for reader, move in zip(READERS, moves)) == EXITS
                    ranks = pair_heights(moves, EXITS)
                    assert sorted(ranks.values()) == list(range(1, 10))
                    physical_record(cycle, moves, lag)
                    emitted_checks += 1
                if lag and lag > attestations.get(cut_row, {}).get("lag", 0):
                    attestations[cut_row] = {"cycle": cycle, "cut": cut, **physical_record(cycle, moves, lag)}
                    emitted_checks += 1
                histograms[cut_row][lag] += weight
                rows[(cycle, cut, partial0, partial2)] += 1
                native_count += 1
                labelled_count += weight
    for template, count in rows.items():
        assert count == factorial(n - len(template[2])) * factorial(n - len(template[3]))
    assert set(templates) == set(rows) and name_count <= 8
    assert sum(sum(row.values()) for row in histograms.values()) == labelled_count
    partition_cap = max(sum(map(chain_capacity, shape)) for n_nodes in range(10)
                        for shape in partitions(n_nodes, n_nodes) if shape != (9,))
    assert partition_cap + 10 + 7 + 1 == 69
    exit_names = perm(n - len(READERS), len(EXITS))
    return {"upper_except_single_nine_chain": 69, "normalized_templates": len(templates),
            "template_counts_by_cut_row": Counter(cut[0] for _, cut, _, _ in templates),
            "distinct_named_sites_max": name_count, "keys_classified": native_count,
            "labelled_keys": labelled_count * exit_names, "labelled_lag_counts_by_cut_row": {
                letter: {lag: count * exit_names for lag, count in row.items()} for letter, row in histograms.items()},
            "physical_examples": emitted_checks, "maximum_certificates": attestations}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "N8", "N9"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 180)
    inputs = [Path(__file__), Path(__file__).with_name("bounds.py"), Path(__file__).with_name("construct.py"),
              Path(__file__).with_name("two_sided.py")]
    protocol["followup_code_and_inputs"] = {p.name: sha256(p.read_bytes()).hexdigest() for p in inputs}
    if args.stage == "freeze":
        save("NINE_CHAIN_FREEZE_REPLAY.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "NINE_CHAIN_FREEZE_REPLAY.json")["protocol"] == protocol
    n = int(args.stage[1:])
    cap = 30 if n == 8 else 150
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    started = process_time()
    result = run(n)
    save(f"NINE_CHAIN_N{n}.json", {"utc_start": args.utc, "cpu_seconds": process_time() - started, **result})


if __name__ == "__main__":
    main()
