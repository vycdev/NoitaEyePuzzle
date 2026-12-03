"""Synthetic copy-consistency screen for a hidden Trifid output chart."""

import hashlib
import json
import random
import signal
from collections import defaultdict
from itertools import combinations, permutations, product
from pathlib import Path
from time import perf_counter


SEEDS = range(202612030180, 202612030188)
PERIODS = (3, 5, 7)
WRONG_PERIODS = (5, 7, 3)
SPANS = ((0, 12), (12, 24))
LABEL_COUNT = 83
STAGES = ("training", "combined")
ARMS = ("true", "mismatched_copy", "wrong_period")


def weave(source, period):
    woven = []
    for start in range(0, len(source), period):
        block = source[start:start + period]
        stream = [digit for axis in zip(*block) for digit in axis]
        woven.extend(tuple(stream[i:i + 3]) for i in range(0, len(stream), 3))
    return tuple(woven)


def make_plant(seed):
    rng = random.Random(seed)
    cube = list(product(range(5), repeat=3))
    bank = rng.sample(cube, 27)
    source = [[rng.choice(bank) for _ in range(26)] for _ in PERIODS]
    for right, (start, stop) in enumerate(SPANS, start=1):
        source[right][start:stop] = source[0][start:stop]
    source = tuple(map(tuple, source))

    woven = tuple(weave(row, period) for row, period in zip(source, PERIODS))
    used = {cell for row in woven for cell in row}
    chart = sorted(used) + rng.sample([cell for cell in cube if cell not in used],
                                      LABEL_COUNT - len(used))
    rng.shuffle(chart)
    labels = {cell: label for label, cell in enumerate(chart)}
    ciphertext = tuple(tuple(labels[cell] for cell in row) for row in woven)
    assert len(labels) == LABEL_COUNT
    return source, chart, ciphertext


def inverse_slots(row, period):
    """Return source triples of symbolic (output-label, axis) variable IDs."""
    decoded = []
    for start in range(0, len(row), period):
        block = row[start:start + period]
        size = len(block)
        slots = [3 * label + axis for label in block for axis in range(3)]
        decoded.extend(zip(slots[:size], slots[size:2 * size], slots[2 * size:]))
    return decoded


def inverse_values(row, period, chart):
    """Numeric oracle using a direct source-cell to wire-position calculation."""
    decoded = []
    for start in range(0, len(row), period):
        size = min(period, len(row) - start)
        for offset in range(size):
            cell = []
            for axis in range(3):
                wire_offset, component = divmod(axis * size + offset, 3)
                cell.append(chart[row[start + wire_offset]][component])
            decoded.append(tuple(cell))
    return tuple(decoded)


def aligned_positions(span, shift):
    start, stop = span
    return [(pos, start + (pos - start + shift) % (stop - start))
            for pos in range(start, stop)]


class Closure:
    def __init__(self, label_count):
        self.parents = list(range(3 * label_count))

    def root(self, cell):
        while self.parents[cell] != cell:
            self.parents[cell] = self.parents[self.parents[cell]]
            cell = self.parents[cell]
        return cell

    def add_copy(self, left, right, span, shift):
        for i, j in aligned_positions(span, shift):
            for a, b in zip(left[i], right[j]):
                self.parents[self.root(a)] = self.root(b)

    def summarize(self):
        roots = [self.root(cell) for cell in range(len(self.parents))]
        signatures = defaultdict(list)
        for label, start in enumerate(range(0, len(roots), 3)):
            signatures[tuple(roots[start:start + 3])].append(label)
        collisions = sorted(pair for group in signatures.values()
                            for pair in combinations(group, 2))
        return {"classes": len(set(roots)), "colliding_labels": collisions,
                "rejected": bool(collisions)}


def screen(ciphertext, label_count, periods, spans, shift=0):
    closure = Closure(label_count)
    left = inverse_slots(ciphertext[0], periods[0])
    second = inverse_slots(ciphertext[1], periods[1])
    closure.add_copy(left, second, spans[0], shift)
    training = closure.summarize()

    third = inverse_slots(ciphertext[2], periods[2])
    closure.add_copy(left, third, spans[1], shift)
    combined = closure.summarize()
    return {"training": training, "combined": combined}


def tiny_chart_masks(rows, label_count, periods, spans):
    """Mark each concrete legal chart by an independent bit in the pair masks."""
    cube = list(product(range(2), repeat=3))
    pair_masks = (defaultdict(int), defaultdict(int))
    table_count = 0
    for table_count, chart in enumerate(permutations(cube, label_count), start=1):
        table_bit = 1 << (table_count - 1)
        decoded = [{row: inverse_values(row, period, chart) for row in rows}
                   for period in periods]
        for right, ((start, stop), masks) in enumerate(zip(spans, pair_masks), start=1):
            buckets = defaultdict(list)
            for row, cells in decoded[right].items():
                buckets[cells[start:stop]].append(row)
            for row, cells in decoded[0].items():
                for other in buckets.get(cells[start:stop], ()):
                    masks[row, other] |= table_bit
    return pair_masks, table_count


def validate_tiny():
    periods = (1, 2, 3)
    spans = ((0, 2), (1, 3))
    validation = []
    for label_count in (2, 3):
        rows = list(product(range(label_count), repeat=3))
        (training_masks, heldout_masks), table_count = tiny_chart_masks(
            rows, label_count, periods, spans)
        counts = {stage: {"legal": 0, "forced_collision": 0, "retained_no_legal_chart": 0}
                  for stage in STAGES}
        first_gap = None
        for ciphertext in product(rows, repeat=3):
            left, second, third = ciphertext
            training = training_masks.get((left, second), 0)
            combined = training & heldout_masks.get((left, third), 0)
            results = screen(ciphertext, label_count, periods, spans)
            for stage, chart_mask in zip(STAGES, (training, combined)):
                rejected = results[stage]["rejected"]
                if rejected:
                    assert not chart_mask, (label_count, stage, ciphertext)
                    counts[stage]["forced_collision"] += 1
                elif chart_mask:
                    counts[stage]["legal"] += 1
                else:
                    assert label_count != 2, (stage, ciphertext)
                    counts[stage]["retained_no_legal_chart"] += 1
                    if first_gap is None:
                        first_gap = {"ciphertext": ciphertext, "stage": stage}
        assert all(count["legal"] and count["forced_collision"] for count in counts.values())
        validation.append({"label_count": label_count, "packets": len(rows) ** 3,
                           "injective_charts": table_count, "counts": counts,
                           "first_retained_no_legal_chart": first_gap})
    return validation


def run_case(seed):
    source, chart, ciphertext = make_plant(seed)
    results = {}
    for arm, periods, shift in zip(ARMS, (PERIODS, PERIODS, WRONG_PERIODS), (0, 6, 0)):
        stages = screen(ciphertext, LABEL_COUNT, periods, SPANS, shift)
        decoded = tuple(inverse_values(row, period, chart)
                        for row, period in zip(ciphertext, periods))
        mismatches = [sum(decoded[0][i] != decoded[right][j]
                          for i, j in aligned_positions(span, shift))
                      for right, span in enumerate(SPANS, start=1)]
        known_chart_check = (decoded == source and mismatches == [0, 0]
                             if arm == "true" else all(mismatches))
        results[arm] = {"known_chart_check": known_chart_check,
                        "known_chart_mismatches": mismatches, **stages}
    return {"seed": seed, "ciphertext": ciphertext,
            "occupied_labels": len({label for row in ciphertext for label in row}),
            "arms": results}


def main():
    signal.alarm(600)
    started = perf_counter()
    root = Path(__file__).resolve().parents[3]
    note = (root / "notes/work/WORK_W018.md").read_text(encoding="utf-8")
    protocol = note.split("## Test as fixed before running\n", 1)[1].split("\n## What was run", 1)[0]
    validation = validate_tiny()
    cases = [run_case(seed) for seed in SEEDS]
    counts = {arm: {stage: sum(case["arms"][arm][stage]["rejected"] for case in cases)
                    for stage in STAGES} for arm in ARMS}
    charts_valid = all(case["arms"][arm]["known_chart_check"] for case in cases for arm in ARMS)
    qualifies = (charts_valid and counts["true"]["combined"] == 0
                 and counts["mismatched_copy"]["combined"] >= 6
                 and counts["wrong_period"]["combined"] >= 6)
    receipt = {"protocol_section_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
               "runtime_seconds": perf_counter() - started, "tiny_validation": validation,
               "cases": cases, "rejections": counts, "known_charts_valid": charts_valid,
               "qualification_passed": qualifies}
    print(json.dumps(receipt, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
