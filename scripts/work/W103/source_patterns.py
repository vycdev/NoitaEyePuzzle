"""Verify that literal survivor witnesses change the synthetic source pattern."""

import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median
from time import perf_counter

from registration_replay import ROOT, replay_setting, reproduce_plant


TITLE = "### Follow-up 13 — Check whether the alternate sources differ under any simple relabelling\n"
RECEIPTS = ROOT / "results/work/W103"
LAYOUT = RECEIPTS / "subwindows.json"
SCREEN = RECEIPTS / "chart_free.json"
WITNESSES = RECEIPTS / "survivors.jsonl"


def canonical(source):
    seen = {}
    return tuple(seen.setdefault(cell, len(seen)) for cell in source)


def pair_count(counts):
    return sum(n * (n - 1) // 2 for n in counts.values())


def main():
    start = perf_counter()
    protocol = (ROOT / "notes/work/WORK_W103.md").read_text().split(TITLE, 1)[1]
    protocol = protocol.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    frozen = json.loads(LAYOUT.read_text())["layout"]["selected"]
    menu = dict(frozen["menu"])
    scoreboard = {r["seed"]: r["arms"][0] for r in json.loads(SCREEN.read_text())["cases"]}
    witnesses = [json.loads(line) for line in WITNESSES.read_text().splitlines()][1:-1]
    patterns = defaultdict(set)
    receipts = []
    for candidate in witnesses:
        if candidate["status"] != "witness":
            continue
        seed, i = candidate["seed"], candidate["menu_index"]
        rows = tuple(map(tuple, scoreboard[seed]["ciphertext"]))
        shift, = [r["shift"] for r in scoreboard[seed]["score"] if r["menu_index"] == i and r["shift"]]
        source, _ = reproduce_plant(seed, frozen["tracts"], rows)
        chart = list(map(tuple, candidate["best_chart"]))
        alternative, _, report = replay_setting(rows, chart, (3, 5, 7), menu[i], shift)
        assert report["known_chart_mismatches"] == [0, 0]
        a = tuple(cell for row in source for cell in row)
        b = tuple(cell for row in alternative for cell in row)
        assert len(a) == len(b) == 78
        changed = [(x, y) for x, y in combinations(range(len(a)), 2) if (a[x] == a[y]) != (b[x] == b[y])]
        count = pair_count(Counter(a)) + pair_count(Counter(b)) - 2 * pair_count(Counter(zip(a, b)))
        assert len(changed) == count and (canonical(a) != canonical(b)) == bool(count)
        if changed:
            patterns[seed].add(canonical(b))
        receipts.append({"seed": seed, "menu_index": i, "disagreeing_pairs": count,
                         "first_disagreeing_pair": changed[0] if changed else None})
    counts = [r["disagreeing_pairs"] for r in receipts]
    pattern_histogram = Counter(map(len, patterns.values()))
    print(json.dumps({"protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
                      "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                      "input_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                       for p in (LAYOUT, SCREEN, WITNESSES)},
                      "checked_witnesses": len(receipts),
                      "distinct_from_plant": sum(n > 0 for n in counts),
                      "packets_with_alternative": len(patterns),
                      "different_patterns_per_packet": sorted(pattern_histogram.items()),
                      "different_pairs_min_median_max": [min(counts), median(counts), max(counts)] if counts else [],
                      "records": receipts, "wall_seconds": perf_counter() - start},
                     separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
