#!/usr/bin/env python3
"""Rebuild the short Hall/extension certificate from E3's physical rows."""

import json
import math
import time
from collections import defaultdict
from typing import NamedTuple

import screen


class Observation(NamedTuple):
    segment: int
    phrase: int
    index: int
    label: int


def physical_trigrams(rows):
    values = []
    covered = set()
    assert len(rows) % 2 == 0
    for pair in range(len(rows) // 2):
        y = 2 * pair
        top, bottom = rows[y:y + 2]
        for x in range(0, max(len(top), len(bottom)), 3):
            tile = top[x:x + 3], bottom[x:x + 3]
            for path in (((0, 0), (0, 1), (1, 0)), ((1, 2), (1, 1), (0, 2))):
                digits = [tile[r][c] for r, c in path if c < len(tile[r])]
                if not digits:
                    continue
                assert len(digits) == 3 and all(0 <= digit < 5 for digit in digits)
                cells = {(y + r, x + c) for r, c in path}
                assert covered.isdisjoint(cells)
                covered.update(cells)
                values.append(int("".join(map(str, digits)), 5))
    assert len(covered) == sum(map(len, rows))
    return values, len(covered)


def observe(values):
    by_label = defaultdict(list)
    by_index = {}
    segment, phrase = 0, 1
    for index, label in enumerate(values[1:], 1):
        if label in screen.MARKERS:
            segment += 1
            phrase = 0
        else:
            cell = Observation(segment, phrase, index, label)
            by_label[label].append(cell)
            by_index[index] = cell
            phrase += 1
    for cells in by_label.values():
        cells.sort(key=lambda cell: (cell.phrase, cell.index))
    return by_label, by_index


def ordered_choice_count(limits):
    """Assign labels from the most constrained to the least constrained."""
    return math.prod(max(0, limit - used) for used, limit in enumerate(sorted(limits.values())))


def slot_choice_count(limits, pin=None):
    """Visit slots high to low, counting filled or skipped possibilities."""
    if pin is not None:
        pinned_label, pinned_slot = pin
        if pinned_slot >= limits[pinned_label]:
            return 0
        limits = {label: limit for label, limit in limits.items() if label != pinned_label}
    ways = [1] + [0] * len(limits)
    for slot in reversed(range(max(limits.values(), default=0))):
        if pin is not None and slot == pinned_slot:
            continue
        eligible = sum(slot < limit for limit in limits.values())
        for used in reversed(range(eligible)):
            ways[used + 1] += ways[used] * (eligible - used)
    return ways[-1]


def main():
    start = time.perf_counter()
    source = screen.ROOT / "data/derived/messages.json"
    e3 = json.loads(source.read_text(encoding="utf-8"))["messages"]["east3"]
    values, eye_count = physical_trigrams(e3["rows"])
    assert values == e3["values"]
    assert tuple(enumerate(values)) == screen.load_e3_csv()
    by_label, by_index = observe(values)

    receipt = json.loads((screen.OUTPUT / "screen.json").read_text(encoding="utf-8"))
    assert len(receipt["forced_duplicates"]) == 1
    target = receipt["forced_duplicates"][0]
    left, right = [
        tuple(by_index[index] for index, _ in boundary)
        for boundary in target["cells"]
    ]
    assert [
        [[cell.index, cell.label] for cell in pair] for pair in (left, right)
    ] == target["cells"]
    assert all(cell.segment == 0 for cell in (*left, *right))
    assert left[0].label == right[0].label
    assert all(pair[0].phrase + 1 == pair[1].phrase for pair in (left, right))

    following = right[1].label
    upper_fact = by_label[following][0]
    bound = screen.D + upper_fact.phrase - 1
    prefix = upper_fact.phrase - 1
    witnesses = [cells[0] for _, cells in sorted(by_label.items()) if cells[0].phrase <= prefix]
    assert len(witnesses) == screen.D + prefix == bound
    assert following not in {cell.label for cell in witnesses}
    assert left[1].phrase == bound - screen.D
    # The latest code cannot be unavailable even at its binding early use: j = k+1.
    assert upper_fact.phrase == (bound - screen.D) + 1

    limits = {label: screen.D + cells[0].phrase for label, cells in by_label.items()}
    total = ordered_choice_count(limits)
    assert total == slot_choice_count(limits) > 0
    pinned = {slot: slot_choice_count(limits, (following, slot)) for slot in range(bound + 1)}
    assert sum(pinned.values()) == total == pinned[bound]
    assert all(pinned[slot] == 0 for slot in range(bound))

    weakened = []
    without_occurrence = []
    for cell in [*witnesses, upper_fact]:
        label = cell.label
        alternative = bound + 1 if label == following else bound - 1
        relaxed = dict(limits)
        relaxed[label] = screen.D + upper_fact.phrase + (label == following)
        count = slot_choice_count(relaxed, (following, alternative))
        assert count > 0
        weakened.append({"cell": cell, "alternative_index": alternative, "pinned_count": count})

        # Remove this observation from the deadline computation only.
        following_cells = by_label[label][1:]
        relaxed[label] = (
            screen.D + following_cells[0].phrase if following_cells else max(limits.values())
        )
        feasible = slot_choice_count(relaxed, (following, alternative))
        without_occurrence.append({
            "cell": cell,
            "remaining_first_deadline": following_cells[0].phrase if following_cells else None,
            "alternative_index": alternative,
            "alternative_count": feasible,
        })

    screen.save("certificate.json", {
        "physical_eyes": eye_count, "reconstructed_trigrams": len(values),
        "observation_fields": Observation._fields,
        "capacity_deadline": prefix, "visible_labels_due": witnesses,
        "forced_label_upper_fact": upper_fact, "forced_index": bound,
        "duplicate_boundaries": (left, right), "creation_parent": left[1],
        "available_charts": total, "available_chart_and_hidden_code_pairs": total * screen.D,
        "chart_counts_pinned_target_label": pinned,
        "relaxed_deadlines": weakened,
        "single_occurrence_deadline_removals": without_occurrence,
        "elapsed_seconds": time.perf_counter() - start,
    })
    redundant = sum(item["alternative_count"] == 0 for item in without_occurrence)
    print(f"Certificate: {eye_count} eyes, {len(witnesses)} early labels, "
          f"label {following} forced to {bound}, {redundant} redundant cell removals")


if __name__ == "__main__":
    main()
