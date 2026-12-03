"""Exhaust row count profiles and replay an observationally equivalent bundled field."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product
import time

from screen import plants, run_menu, save, utc


LAYOUT = (2, 2, 7, 2)


def example_panel(corner, outside_via_flank):
    row = list(range(33))
    if corner == 4:
        row[1] = 81 if outside_via_flank else row[1]
        left, right = (51, 52), (61, 62)
    else:
        left = (11, 12) if corner < 2 else (21, 22)
        right = (31, 32) if corner % 2 == 0 else (41, 42)
    row[2:4], row[7:9] = left, right
    return tuple(row)


def complete_triplet(train, held):
    for training in combinations(train, 3):
        used = set(training)
        if len(used) != 3 or 4 in used:
            continue
        missing, = set(range(4)) - used
        if any((l == missing and r in used) or (r == missing and l in used)
               for l, r in combinations(held, 2)):
            return True
    return False


def audit_profiles():
    counts = Counter()
    panels = {outside: [example_panel(i, outside) for i in range(5)] for outside in (False, True)}
    for train in combinations_with_replacement(range(5), 6):
        seen_train = set(train) - {4}
        for held in combinations_with_replacement(range(5), 3):
            seen_hold = set(held) - {4}
            actual_pass = (
                len(seen_train) >= 3 and seen_train | seen_hold == set(range(4))
                and len(seen_hold) >= 2 and bool(seen_hold & seen_train)
            )
            assert complete_triplet(train, held) == actual_pass
            counts["profiles"] += 1
            counts["passes"] += actual_pass
            counts["train_four_profiles"] += len(seen_train) == 4
            counts["train_four_passes"] += len(seen_train) == 4 and actual_pass
            for pool in panels.values():
                score = run_menu(tuple(pool[i] for i in train + held), (LAYOUT,))
                assert score["pass"] == actual_pass
                assert (score["selected"] is not None) == (len(seen_train) >= 3)
                if score["selected"] is not None:
                    assert score["combined_counts"] == [train.count(i) + held.count(i) for i in range(4)]
                    assert score["holdout_distinct"] == len(seen_hold)
                    assert score["replicated_train_cells"] == len(seen_train & seen_hold)
                counts["selector_replays"] += 1
    return dict(counts)


def bundled_replay():
    checked = 0
    for case in range(24):
        layout, arms = plants(case)
        a, w, c, v = layout
        source = arms["two_slot"]
        left = sorted({row[a:a + w] for row in source})
        right = sorted({row[c:c + v] for row in source})
        bank = tuple(l + r for l, r in product(left, right))
        chosen_codes = [bank.index(row[a:a + w] + row[c:c + v]) for row in source]
        assert set(chosen_codes) == set(range(4))
        reconstructed = tuple(row[:a] + bank[code][:w] + row[a + w:c] + bank[code][w:] + row[c + v:]
                              for row, code in zip(source, chosen_codes))
        assert reconstructed == source
        checked += sum(map(len, source))
    return checked


def main():
    started = utc()
    t = time.perf_counter()
    cpu = time.process_time()
    result = {"table_profiles": audit_profiles(), "bundled_values_replayed": bundled_replay(),
              "run": {"start": started, "end": utc(), "seconds": time.perf_counter() - t,
                      "cpu_seconds": time.process_time() - cpu}}
    save("decision_audit", result)
    print(result)


if __name__ == "__main__":
    main()
