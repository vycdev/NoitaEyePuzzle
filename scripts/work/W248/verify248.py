"""Independently replay the two original 64-cell bodies for every W114 explanation."""

import time
from collections import Counter, namedtuple
from itertools import combinations

from boundary import verify_body
from model248 import (
    LEFT, RIGHT, W012, Carriers, Placement, bind_replay, compatible_hosts, coordinate,
    corpus, inventory, load, representative_hosts, write,
)


def carrier_reduction_check():
    host = namedtuple("Host", "final_two suffix")
    matching = tuple(host(i, i) for i in range(6))
    blockers = (host(0, 1), host(1, 2))
    assert compatible_hosts(blockers)
    assert not any(compatible_hosts((*blockers, item)) for item in matching[:3])
    assert any(compatible_hosts((*blockers, item)) for item in matching)
    basis, exact = representative_hosts(matching)
    assert exact and len(basis) == 5
    checks = 0
    for endpoints in combinations(range(6), 2):
        for suffixes in combinations(range(6), 2):
            for tails in (suffixes, suffixes[::-1]):
                bound = tuple(host(a, b) for a, b in zip(endpoints, tails))
                assert any(compatible_hosts((*bound, item)) for item in basis)
                checks += 1
    return checks


def check(language, inputs):
    short, _, alphabet = corpus(language, inputs)
    receipt = load(f"results/work/W248/screen_{language}.json", inputs)
    assert receipt["inputs"][W012.CORPORA[language]] == inputs[W012.CORPORA[language]]
    by_location = {coordinate(row): row for row in short}
    hosts = Carriers([row for row in short if row.rune <= 25])
    slots = inventory(alphabet)
    stats = Counter()
    for case in receipt["stress_cases"]:
        truth = Placement(**case["truth"])
        pairs = [(truth, truth)]
        pairs.extend(tuple(Placement(**data) for data in alias["old_sources"])
                     for alias in case["aliases"])
        for i, pair in enumerate(pairs):
            assert all(p == by_location[coordinate(p)] for p in pair)
            texts = tuple(p.text for p in pair)
            homes = hosts.assign(texts)
            assert homes is not None
            for source, host, cells, span in zip(texts, homes, case["first_two_observations"], (LEFT, RIGHT)):
                replay = bind_replay(source, host, cells, span, slots)
                assert replay is not None
                stats["original_64_cell_cipher_replays"] += 1
                stats["independent_tag_cells"] += verify_body(source, replay, slots)
            stats["genuine_pairs" if i == 0 else "alternative_pairs"] += 1
    assert stats["alternative_pairs"] == receipt["stress_counts"]["all"]["total"]
    return stats


if __name__ == "__main__":
    start, clock = W012.utc(), time.perf_counter()
    inputs = {}
    counts = {language: check(language, inputs) for language in ("EN", "FI")}
    result = {"start": start, "finish": W012.utc(), "seconds": time.perf_counter() - clock,
              "counts": counts, "carrier_reduction_cases": carrier_reduction_check(), "inputs": inputs}
    write("original_replay.json", result)
    print(counts, result["seconds"], flush=True)
