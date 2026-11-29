"""Finite contradictions for the pure cyclic advance comparators."""
from collections import defaultdict
from itertools import combinations
import json
import time

from fa2101_glyphs import bodies, published_sheet


def separated_witnesses(sheet, cycle):
    same_body = []
    across_bodies = []
    for name, row in sheet.items():
        for a, b in combinations(range(len(row)), 2):
            if row[a] == row[b] and (b - a) % cycle in {1, cycle - 1}:
                same_body.append([name, a + 1, name, b + 1, row[a]])
    for (left_name, left), (right_name, right) in combinations(sheet.items(), 2):
        for a, glyph in enumerate(left):
            for b in range(len(right)):
                if right[b] == glyph and (b - a) % cycle in {1, cycle - 1}:
                    across_bodies.append([left_name, a + 1, right_name, b + 1, glyph])
    return {"one_based_within_body": same_body, "one_based_cross_body": across_bodies}


def widened_bank_certificate(sheet, cycle, bank_size):
    # If a card starts in slot q, its appearances at phases t require bank slots q-t.
    # The bank must contain the union. Rotate the whole cyclic coordinate system
    # so the first card starts at zero, then enumerate all other distinct slots.
    by_label = defaultdict(set)
    for row in sheet.values():
        for clock, label in enumerate(row):
            by_label[label].add(clock % cycle)
    ranked = sorted(by_label, key=lambda label: (-len(by_label[label]), label))
    mask = (1 << cycle) - 1
    rotations = {}
    for label in ranked:
        initial = sum(1 << ((-phase) % cycle) for phase in by_label[label])
        rotations[label] = [
            ((initial << offset) | (initial >> (cycle - offset))) & mask
            for offset in range(cycle)
        ]

    def fits(labels, bank_mask, used):
        if bank_mask.bit_count() > bank_size:
            return False
        if not labels:
            return True
        first, *rest = labels
        for offset, slots in enumerate(rotations[first]):
            if not (used >> offset) & 1 and fits(rest, bank_mask | slots, used | (1 << offset)):
                return True
        return False

    # These finite subsets suffice if they give a contradiction. A verdict of
    # no certificate is merely a passed necessary check for the tested subsets.
    for count in range(1, min(len(ranked), 8) + 1):
        labels = ranked[:count]
        if not fits(labels[1:], rotations[labels[0]][0], 1):
            return {
                "bank_size": bank_size,
                "phases_by_label": {label: sorted(by_label[label]) for label in labels},
                "distinct_label_phase_observations": sum(len(by_label[label]) for label in labels),
                "possible_slot_assignments_within_bank": 0,
            }
    return None


def inspect(sheet, cycle, readers):
    checks = separated_witnesses(sheet, cycle)
    return {
        **checks,
        "widened_certificate": widened_bank_certificate(sheet, cycle, readers),
    }


def main():
    deck = [5, 4, 3, 2, 1, 0, 6]
    sites = [0, 2]
    positive = {
        "A": [deck[(clock + sites[clock % 2]) % 7] for clock in range(12)],
        "B": [deck[(clock + sites[(clock + 1) % 2]) % 7] for clock in range(12)],
    }
    negative = {"A": [0, 0, 0], "B": [0, 0, 0]}
    accepted = inspect(positive, 7, 2)
    rejected = inspect(negative, 7, 2)
    assert not any(accepted.values()) and all(rejected.values())
    started = time.process_time()
    actual = inspect(bodies(published_sheet()), 83, 27)
    # Fact 95 uses one-based stripped clocks. Fact 96 asserts exclusion;
    # its count refers to the particular historical proof.
    fact_95 = (
        ["east3", 20, "east3", 102, 47] in actual["one_based_within_body"]
        and any(row[:4] == ["east1", 66, "west1", 67] for row in actual["one_based_cross_body"])
    )
    fact_96 = actual["widened_certificate"] is not None
    print(json.dumps({
        "synthetic": {"satisfying": accepted, "violating": rejected},
        "published": actual,
        "fact_95_witnesses_match": fact_95,
        "fact_96_exclusion_matches": fact_96,
        "cpu_seconds": time.process_time() - started,
        "verdict": "AGREE" if fact_95 and fact_96 else "NOT RE-DERIVED",
    }, indent=2))


if __name__ == "__main__":
    main()
