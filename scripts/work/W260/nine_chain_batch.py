"""Exhaust every qualified nine-chain diagram at N10 and N11."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from math import factorial, perm
from pathlib import Path
import resource
import subprocess
from time import process_time

from bounds import inverse
from nine_chain import EXITS, compact_shapes
from physical import READERS, certify, forward_ranks, graph_from_decks
from run import GENERATED, OUT, freeze, payload, save
from templates import rank_completion, representative_rows


HEADER = "Follow-up 14 — Exhaust the nine-chain subfamily at N10 and N11"
SOURCE = Path(__file__).with_name("templates.cpp")


def build():
    text = SOURCE.read_text()
    entry = """int main() {
    int n;
    Cycle cycle{};
    std::cin >> n >> cycle[0] >> cycle[1] >> cycle[2];
    assert(n == 12 || n == 13);"""
    edits = {entry: "void screen_one(int n, const Cycle &cycle, int num_first) {\n    assert(n == 10 || n == 11);",
             "    while (std::cin >> weight) {": "    for (int i = 0; i < num_first; ++i) {\n        std::cin >> weight;",
             "scanned <= 128": "scanned <= 8"}
    for old, new in edits.items():
        assert text.count(old) == 1
        text = text.replace(old, new)
    text += """
int main() {
    int templates;
    std::cin >> templates;
    for (int index = 0; index < templates; ++index) {
        int n, rows;
        Cycle cycle{};
        std::cin >> n >> cycle[0] >> cycle[1] >> cycle[2] >> rows;
        assert(std::cin.good());
        std::cout << "template " << index << '\\n';
        screen_one(n, cycle, rows);
    }
}
"""
    source = GENERATED / "nine_chain_batch.cpp"
    with source.open("x") as output:
        output.write(text)
    executable = GENERATED / "nine_chain_batch"
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Wpedantic", source, "-o", executable], check=True)
    return sha256(source.read_bytes()).hexdigest()


def create_menu(n):
    diagrams = compact_shapes(n)
    assert diagrams.keys() == compact_shapes(8).keys()
    infos = []
    path = GENERATED / f"NINE_CHAIN_BATCH_N{n}_MENU.txt"
    with path.open("x") as menu:
        print(len(diagrams), file=menu)
        for (cycle, cut, front, last), weight in sorted(diagrams.items()):
            first, third = dict(front), dict(last)
            reps, _ = representative_rows(n, first, third, cycle)
            print(n, *cycle, len(reps), file=menu)
            print(*(third.get(site, -1) for site in range(n)), file=menu)
            for row, count in reps.items():
                print(count, *row, file=menu)
            infos.append((cycle, cut, first, third, weight, reps))
    return path, infos


def parse(n, packet, infos):
    suffix_histograms = defaultdict(Counter)
    witnesses = {}
    batch = 0
    replayed = 0
    total_unweighted = 0
    total_weighted = 0
    seen = set()
    exit_names = perm(n - len(READERS), len(EXITS))
    with packet.open() as handle:
        for line in handle:
            kind, *items = line.split()
            if kind == "template":
                assert not seen and int(items[0]) == batch
                cycle, cut, first, third, weight, reps = infos[batch]
                cut_row = cut[0]
                ordinal0 = {row: index for index, row in enumerate(reps)}
                undo = dict(zip(cycle, cycle[-1:] + cycle[:-1]))
                third_count = factorial(n - len(third))
                maximum = 0
                cyclic_seen = False
            elif kind == "key":
                ordinal, lag = map(int, items[:2])
                p0 = tuple(map(int, items[2:2 + n]))
                p2 = tuple(map(int, items[2 + n:2 + 2 * n]))
                assert ordinal == ordinal0[p0] * third_count + rank_completion(p2, third) + 1 and ordinal not in seen
                seen.add(ordinal)
                p1 = tuple(undo.get(slot, slot) for slot in p0)
                assert tuple(move[reader] for reader, move in zip(READERS, (p0, p1, p2))) == EXITS
                actions = tuple(inverse(move) for move in (p0, p1, p2))
                root, graph = graph_from_decks(actions, cycle=cycle)
                expected = [tuple(map(int, row.split(","))) for row in items[2 + 2 * n:]]
                assert expected[0][0] == root and {row[0]: row[1:] for row in expected} == graph
                assert forward_ranks(root, graph)[0] == lag
                proof = certify(actions, lag, root, graph)
                if lag > witnesses.get(cut_row, {}).get("lag", 0):
                    witnesses[cut_row] = {"cycle": cycle, "cut": cut, **proof}
                maximum = max(lag, maximum)
                cyclic_seen |= not lag
                replayed += 1
            elif kind == "hist":
                assert set(range(1, 9)) <= seen
                unweighted, weighted = map(int, items[:2])
                counts = dict(tuple(map(int, pair.split(","))) for pair in items[2:])
                assert max(counts) == maximum and (0 in counts) == cyclic_seen
                assert sum(counts.values()) == weighted == factorial(n - len(first)) * third_count
                assert unweighted == len(reps) * third_count
                total_unweighted += unweighted
                total_weighted += weight * weighted * exit_names
                suffix_histograms[cut_row].update({lag: count * weight * exit_names for lag, count in counts.items()})
                seen.clear()
                batch += 1
            else:
                raise ValueError(f"Unknown batch record {kind}")
    assert not seen and batch == len(infos)
    assert sum(sum(row.values()) for row in suffix_histograms.values()) == total_weighted
    return {"physical_cases": replayed, "keys_classified": total_unweighted, "labelled_keys": total_weighted,
            "templates_checked": batch, "labelled_lag_counts_by_cut_row": suffix_histograms,
            "maximum_certificates": witnesses}


def children_seconds():
    rusage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return rusage.ru_utime + rusage.ru_stime


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "N10", "N11"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 220)
    sources = [Path(__file__), SOURCE, Path(__file__).with_name("nine_chain.py"), Path(__file__).with_name("templates.py")]
    protocol["followup_sources"] = {p.name: sha256(p.read_bytes()).hexdigest() for p in sources}
    if args.stage == "freeze":
        save("NINE_CHAIN_BATCH_FREEZE.json", {"utc": args.utc, "protocol": protocol, "derived_sha256": build()})
        return
    frozen = payload(OUT / "NINE_CHAIN_BATCH_FREEZE.json")
    assert frozen["protocol"] == protocol
    assert sha256((GENERATED / "nine_chain_batch.cpp").read_bytes()).hexdigest() == frozen["derived_sha256"]
    size = int(args.stage[1:])
    cap = 60 if size == 10 else 160
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    started = process_time() + children_seconds()
    menu, infos = create_menu(size)
    packet = GENERATED / f"NINE_CHAIN_BATCH_N{size}.txt"
    with menu.open() as input_data, packet.open("x") as capture:
        subprocess.run([GENERATED / "nine_chain_batch"], stdin=input_data, stdout=capture, check=True)
    result = parse(size, packet, infos)
    elapsed = process_time() + children_seconds() - started
    assert elapsed <= cap
    save(f"NINE_CHAIN_N{size}.json", {"utc_start": args.utc, "cpu_seconds": elapsed, **result,
                                     "packet_sha256": sha256(packet.read_bytes()).hexdigest()})


if __name__ == "__main__":
    main()
