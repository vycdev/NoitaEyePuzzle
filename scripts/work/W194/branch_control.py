"""Randomize beyond each branch's final fork, preserving per-body inventories."""

from collections import Counter
from itertools import combinations
import random
import time

from prefix_ceiling import branch_cutoffs
from replay import independent_menu, physical_bodies, replay, same
from screen import MENU, changed_scored_cells, mismatch_depths, no_doubles, read, run_menu, save, utc


def shuffle(packet, number, cutoffs):
    rng = random.Random(f"W194|branch|{number}")
    rows = []
    counts = []
    for row, cutoff in zip(packet, cutoffs):
        prefix = row[:cutoff + 1]
        suffix = list(row[cutoff + 1:])
        for attempt in range(1, 4097):
            rng.shuffle(suffix)
            if no_doubles((prefix[-1], *suffix)):
                rows.append(prefix + tuple(suffix))
                counts.append(attempt)
                break
        else:
            return None, [*counts, 4096]
    return tuple(rows), counts


def partition_changes(packet, null, stop):
    return sum(
        any((a[i] == b[i]) != (c[i] == d[i]) for (a, c), (b, d) in combinations(zip(packet, null), 2))
        for i in range(stop)
    )


def main():
    started = utc()
    t = time.perf_counter()
    cpu = time.process_time()
    packet = physical_bodies()
    cutoffs = branch_cutoffs(packet)
    depths = mismatch_depths(packet)
    eye = read("primary")["eye"]
    old_menu = independent_menu()
    rows = []
    for number in range(1, 400):
        control, tries = shuffle(packet, number, cutoffs)
        if control is None:
            rows.append({"number": number, "tries": tries, "capped": True})
            continue
        assert mismatch_depths(control) == depths
        for original, shuffled, end in zip(packet, control, cutoffs):
            assert original[:end + 1] == shuffled[:end + 1]
            assert Counter(original[end + 1:]) == Counter(shuffled[end + 1:])
            assert no_doubles(shuffled)
        scored = run_menu(control)
        same(replay(control, old_menu), scored)
        rows.append({"number": number, "tries": tries, **scored,
                     "changed_scored_cells": changed_scored_cells(packet, control),
                     "changed_prefix_partitions": partition_changes(packet, control, 25)})
    completed = [row for row in rows if not row.get("capped")]
    tail = (1 + sum(row["pass"] >= eye["pass"] for row in completed)) / 400
    result = {"cutoffs": cutoffs, "menu_count": len(MENU), "controls": rows, "replayed": len(completed),
              "table_counts": dict(Counter(row["table_count"] for row in completed)),
              "pass_counts": dict(Counter(row["pass"] for row in completed)),
              "inclusive_tail": tail if len(completed) == 399 else None,
              "run": {"start": started, "end": utc(), "seconds": time.perf_counter() - t,
                      "cpu_seconds": time.process_time() - cpu}}
    save("branch", result)
    print({k: v for k, v in result.items() if k != "controls"})


if __name__ == "__main__":
    main()
