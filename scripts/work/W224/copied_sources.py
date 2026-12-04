"""Reuse verified verse-window counts for shared-start source controls."""

import argparse
import json
import random
import time
from collections import defaultdict
from itertools import product

from screen import GENERATED, read_protocol, RESULTS, SHORT, dump, pin, utc
from source_null import LENGTHS, SKIPS, no_double, summarize

GROUPS = {
    "five_starts": (("E1", "W1", "E2"), ("E4", "W4", "E5"), ("W2",), ("E3",), ("W3",)),
    "one_start": (SHORT,),
}


def max_lengths(groups):
    return [max(LENGTHS[SHORT.index(panel)] for panel in group) for group in groups]


def constrain(data, lengths, retained):
    denoms, menu, any_phase, intersection = data
    selected = [lengths.index(length) for length in retained]
    buckets = [i + skip * len(lengths) for skip, i in product(range(len(SKIPS)), selected)]
    sections = [[[row[i] for i in buckets] for row in original]
                for original in (menu, any_phase, intersection)]
    return [denoms[i] for i in selected], *sections, ()


def check_nested_law():
    rng = random.Random(20269203224)
    checked = 0
    for _ in range(64):
        segments = [bytes(rng.choice((0, 1, 3, 5, 6, 82)) for _ in range(length)) for length in (32, 43)]
        steps = bytes(rng.choice((0, 1, 3, 5, 6, 82)) for _ in range(38))
        for segment, skip, group in product(segments, SKIPS, ((9, 12, 27), (12, 27, 38), (3, 17, 26))):
            origins = range(max(0, len(segment) - max(group) + 1))
            for i in origins:
                full = no_double(segment[i:i + max(group)], steps, skip)
                explicit = all(no_double(segment[i:i + length], steps, skip) for length in group)
                assert full == explicit
                checked += 1
    return checked


def run():
    started = utc()
    timer = time.perf_counter()
    protocol = read_protocol(b"### Follow-up 8 ")
    checks = check_nested_law()
    prior = json.loads((RESULTS / "source_null_fast.json").read_bytes())
    path = GENERATED / "source_window_counts_fast.json"
    archive = path.read_bytes()
    assert pin(archive) == {key: prior["bulk"][key] for key in ("bytes", "sha256")}
    data = json.loads(archive)
    lengths = data["lengths"]
    arms = defaultdict(dict)
    for key, group in GROUPS.items():
        retained = max_lengths(group)
        for name, run_data in data["rows"].items():
            rows = run_data["rows"]
            if not rows:
                arms[key][name] = {"status": "UNKNOWN: source counts unavailable"}
                continue
            source = []
            for row in rows:
                outcome = summarize(constrain(row, lengths, retained), len(retained))
                if key == "one_start":
                    for entry in outcome.values():
                        entry["common_exact"] = entry["independent_origins_exact"]
                source.append(outcome)
            arms[key][name] = {"status": prior["arms"][name]["status"], "longest_per_group": retained,
                               "natural": source[0], "controls": source[1:]}
    print(dump(RESULTS / "copied_sources.json", {"started": started, "ended": utc(),
               "seconds": time.perf_counter() - timer, "protocol": pin(protocol), "source_counts": pin(archive),
               "grouping": GROUPS, "nested_fixture_checks": checks, "arms": arms}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run",))
    parser.parse_args()
    run()
