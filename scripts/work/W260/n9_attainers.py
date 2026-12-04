"""Count and physically classify every normalized N9 lag-41 key."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
from math import perm
from pathlib import Path
import resource
import subprocess
from time import process_time

from bounds import READER_SET, complete, inverse, pair_heights
from high_band import EXITS, FREE_NAMES, N, OUTSIDERS, forced_count, normalized_orbits, partner
from physical import READERS, certify, cycle_canonical, graph_from_decks, relabel
from run import GENERATED, OUT, freeze, payload, save


HEADER = "Follow-up 12 — Classify and physically count the N9 extremizers"
SOURCE = Path(__file__).with_name("n9_close.cpp")


def build():
    text = SOURCE.read_text()
    changes = {
        "constexpr int threshold = 42;": "constexpr int threshold = 41;",
        "if (action.forced > 6)": "if (action.forced > 7)",
        "if (action.forced <= 6)": "if (action.forced <= 7)",
        "if (sum > 6)": "if (sum > 7)",
        "sum + third.forced > 6": "sum + third.forced > 7",
        "            assert(lag >= threshold && lag <= 44);": """            assert(lag == threshold);
            std::cout << "attain ";
            for (int site : cycle) std::cout << site;
            std::cout << ' ';
            for (int site : p0) std::cout << site;
            std::cout << ' ';
            for (int site : third.row) std::cout << site;
            std::cout << '\\n';""",
    }
    for old, new in changes.items():
        assert text.count(old) == 1
        text = text.replace(old, new)
    derived = GENERATED / "n9_attainers.cpp"
    with derived.open("x") as output:
        output.write(text)
    executable = GENERATED / "n9_attainers"
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Wpedantic",
                    derived, "-o", executable], check=True)
    return executable, sha256(derived.read_bytes()).hexdigest()


def census_denominator(cycle, thirds):
    forward = dict(zip(cycle, cycle[1:] + cycle[:1]))
    p0_second = forward.get(EXITS[1], EXITS[1])
    if p0_second == EXITS[0]:
        return 0
    firsts = Counter()
    for first in complete(N, {READERS[0]: EXITS[0], READERS[1]: p0_second}):
        firsts[forced_count(first) + forced_count(partner(first, cycle))] += 1
    return sum(a * b for front, a in firsts.items() for tail, b in thirds.items() if 0 < front + tail <= 7)


def chain_shape(moves):
    heights = pair_heights(moves, EXITS)
    counts = Counter(k for k in heights.values() if k is not None)
    shape = []
    for length in range(1, max(counts, default=0) + 1):
        shape.extend([length] * (counts[length] - counts[length + 1]))
    assert sum(shape) == sum(counts.values())
    return tuple(shape), sum(value is None for value in heights.values())


def replay(cycle, first, third):
    moves = first, partner(first, cycle), third
    assert tuple(move[reader] for reader, move in zip(READERS, moves)) == EXITS
    forced = tuple(map(forced_count, moves))
    assert 0 < sum(forced) <= 7
    actions = tuple(inverse(move) for move in moves)
    root, graph = graph_from_decks(actions, cycle=cycle)
    proof = certify(actions, 41, root, graph)
    return actions, forced, proof


def labelled_images(cycle, actions):
    relative = {}
    for anonymous in permutations(FREE_NAMES):
        names = list(range(N))
        for old, new in zip(FREE_NAMES, anonymous):
            names[old] = new
        projected = cycle_canonical(tuple(names[site] for site in cycle))
        relative.setdefault(projected, tuple(names))
    for targets in permutations(sorted(OUTSIDERS), len(EXITS)):
        naming = dict(zip(EXITS, targets))
        naming.update(zip(FREE_NAMES, sorted(OUTSIDERS - set(targets))))
        for group in relative.values():
            names = tuple(naming.get(site, site) for site in group)
            yield cycle_canonical(tuple(names[site] for site in cycle)), tuple(relabel(row, names) for row in actions)


def characterize(path):
    expected_roots, _ = normalized_orbits()
    third_rows = Counter(forced_count(row) for row in complete(N, {READERS[2]: EXITS[2]}))
    group_factor = perm(len(OUTSIDERS), len(EXITS))
    rows = {}
    attainers = defaultdict(set)
    for line in path.read_text().splitlines():
        kind, *items = line.split()
        if kind == "attain":
            label, p0, p2 = items
            pair = tuple(map(int, p0)), tuple(map(int, p2))
            assert pair not in attainers[label]
            attainers[label].add(pair)
        elif kind == "root":
            label, weight, count = items
            cycle = tuple(map(int, label))
            assert label not in rows and len(expected_roots[cycle]) == int(weight)
            assert int(count) == census_denominator(cycle, third_rows)
            rows[label] = {"scanned_keys": int(count), "weight": int(weight), "attaining_keys": 0}
        else:
            lag, hits, p0, p2 = items
            assert kind == "hit" and lag == "41"
            assert int(hits) == len(attainers[label]) and (tuple(map(int, p0)), tuple(map(int, p2))) in attainers[label]
            rows[label]["attaining_keys"] = int(hits)
    assert len(rows) == len(expected_roots)
    assert all(rows[label]["attaining_keys"] == len(attainers[label]) for label in rows)
    labelled_count = sum(row["attaining_keys"] * row["weight"] * group_factor for row in rows.values())
    shapes = Counter()
    descriptions = {}
    checked = 0
    checked_labelled = set()
    for label, keys in attainers.items():
        cycle = tuple(map(int, label))
        for first, third in sorted(keys):
            actions, forced, proof = replay(cycle, first, third)
            moves = tuple(inverse(row) for row in actions)
            canonical_chains, cyclic_pairs = chain_shape(moves)
            signature = str((tuple(sorted(set(cycle) & READER_SET)), forced, canonical_chains, cyclic_pairs))
            shapes[signature] += rows[label]["weight"] * group_factor
            descriptions.setdefault(signature, {"cycle": cycle, **proof})
            checked += 1
            if labelled_count <= 10_000:
                for new_cycle, new_rows in labelled_images(cycle, actions):
                    assert (new_cycle, new_rows) not in checked_labelled
                    initial, graph = graph_from_decks(new_rows, cycle=new_cycle)
                    certify(new_rows, 41, initial, graph)
                    checked_labelled.add((new_cycle, new_rows))
    assert labelled_count == sum(shapes.values())
    if labelled_count <= 10_000:
        assert labelled_count == len(checked_labelled)
    return {"normalized_admitted": sum(row["scanned_keys"] for row in rows.values()),
            "labelled_admitted": sum(row["scanned_keys"] * row["weight"] * group_factor for row in rows.values()),
            "normalized_attainers_physically_checked": checked, "labelled_attainers": labelled_count,
            "labelled_attainers_physically_checked": len(checked_labelled), "orbits": rows,
            "shape_counts": shapes, "shape_certificates": descriptions}


def children_seconds():
    rusage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return rusage.ru_utime + rusage.ru_stime


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 160)
    paths = [Path(__file__), SOURCE, OUT / "N9_CLOSE.json", OUT / "HIGH_N9.json"]
    protocol["followup_code_and_inputs"] = {p.name: sha256(p.read_bytes()).hexdigest() for p in paths}
    if args.stage == "freeze":
        save("N9_ATTAINERS_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "N9_ATTAINERS_FREEZE.json")["protocol"] == protocol
    assert payload(OUT / "N9_CLOSE.json")["exact_n9_finite_maximum"] == 41
    resource.setrlimit(resource.RLIMIT_CPU, (160, 160))
    started = process_time() + children_seconds()
    executable, binary_source_hash = build()
    packet = GENERATED / "N9_ATTAINERS.txt"
    with packet.open("x") as handle:
        subprocess.run([executable], stdout=handle, check=True)
    result = characterize(packet)
    cpu = process_time() + children_seconds() - started
    assert cpu <= 160
    save("N9_ATTAINERS.json", {"utc_start": args.utc, "cpu_seconds": cpu, **result,
                              "generated_source_sha256": binary_source_hash,
                              "packet_sha256": sha256(packet.read_bytes()).hexdigest()})


if __name__ == "__main__":
    main()
