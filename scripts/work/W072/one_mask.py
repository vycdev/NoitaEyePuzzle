"""Measure the joint crib filter when only one overlap-membership mask is supplied."""

import hashlib
import itertools
import json
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

from joint import NULLS_PER_AVAILABLE_PAIR, local_matches, observable_labels
from redacted_chart import counts_at, summaries
from replay import audit_book
from screen import HERE, POP_COUNT, ROOT, WIDTHS, W012, RichIndex, book, digest

SEED = 720091


def explicit_slot_fit(marked_used, marked_shared, other_used):
    present = set(range(marked_used))
    required = set(range(marked_shared))
    return any(
        present.intersection(right) == required
        for right in itertools.combinations(range(3), other_used)
    )


SLOT_FIT = {
    (labels, shared, other): explicit_slot_fit(labels, shared, other)
    for labels in range(4) for shared in range(labels + 1) for other in range(4)
}


class OtherSide:
    """Index the numbers of labels named by each letter on the unmarked side."""

    def __init__(self, candidates, coordinates):
        self.rows = [(text, counts_at(text, coordinates)) for text in candidates]
        self.indices = {text: i for i, text in enumerate(candidates)}
        self.all_bits = (1 << len(candidates)) - 1
        exact = defaultdict(lambda: [0] * 4)
        for i, (_, counts) in enumerate(self.rows):
            for letter, count in counts.items():
                exact[letter][count] |= 1 << i
        self.interval = {}
        for letter, by_count in exact.items():
            by_count[0] = self.all_bits ^ (by_count[1] | by_count[2] | by_count[3])
            for low in range(4):
                union = 0
                for high in range(low, 4):
                    union |= by_count[high]
                    self.interval[letter, low, high] = union

    def count(self, marked_rows, marked_positions, excluded_other):
        allowed = self.all_bits
        if excluded_other is not None:
            allowed ^= 1 << self.indices[excluded_other]
        total = 0
        for text, l_counts in marked_rows:
            shared = counts_at(text, marked_positions)
            match = allowed
            for letter, labels in l_counts.items():
                lo = shared[letter]
                hi = 3 - labels + lo
                absent_mask = self.all_bits if lo == 0 else 0
                match &= self.interval.get((letter, lo, hi), absent_mask)
                if not match:
                    break
            total += POP_COUNT(match)
        return total

    def direct(self, marked_rows, marked_positions, excluded_other):
        total = 0
        for text, l_counts in marked_rows:
            shared = counts_at(text, marked_positions)
            for other, r_counts in self.rows:
                if other != excluded_other and all(
                    SLOT_FIT[labels, shared[letter], r_counts[letter]]
                    for letter, labels in l_counts.items()
                ):
                    total += 1
        return total


def one_disclosure(which, ciphers, candidates, anchors, shared, withheld_right, rng):
    marked, other = which, 1 - which
    original = {anchors[marked][glyph] for glyph in shared}
    marked_rows = [
        (text, counts_at(text, anchors[marked].values())) for text in candidates[marked]
    ]
    other_index = OtherSide(candidates[other], anchors[other].values())
    correct = other_index.count(marked_rows, original, None)
    assert correct == other_index.direct(marked_rows, original, None)
    restricted = marked_rows if marked == 0 else [row for row in marked_rows if row[0] != withheld_right]
    omitted = withheld_right if other == 1 else None
    held = other_index.count(restricted, original, omitted)
    assert held == other_index.direct(restricted, original, omitted)

    multiplicity = Counter(ciphers[marked])
    groups = defaultdict(list)
    for glyph, position in anchors[marked].items():
        groups[multiplicity[glyph]].append(position)
    samples = [(group, len(original.intersection(group))) for group in groups.values()]
    null_histogram = Counter()
    independent = 0
    for draw in range(NULLS_PER_AVAILABLE_PAIR):
        positions = [site for group, length in samples for site in rng.sample(group, length)]
        count = other_index.count(marked_rows, positions, None)
        if draw % 32 == 0:
            assert count == other_index.direct(marked_rows, positions, None)
            independent += 1
        null_histogram[count] += 1
    return correct, held, null_histogram, independent


def measure(language, path, inputs, fixture, rng):
    windows, _, _ = book(language, path, inputs)
    audit = audit_book(language, ROOT / path, WIDTHS)
    assert windows == audit["windows"]
    indexes = {width: RichIndex(windows[width], width) for width in WIDTHS}
    cache = {width: {} for width in WIDTHS}
    per_side = {
        width: {name: Counter() for name in ("plant", "held", "null")} for width in WIDTHS
    }
    audited = Counter()
    for row in fixture["cases"]:
        if "ciphers" not in row:
            continue
        x, y = row["ciphers"]
        ciphers = (x, y)
        anchors = [observable_labels(cipher) for cipher in ciphers]
        shared = anchors[0].keys() & anchors[1].keys()
        candidate_lists = [
            local_matches(indexes[width], audit["windows"][width], cipher, cache[width])
            for width, cipher in zip(WIDTHS, ciphers)
        ]
        for number, width in enumerate(WIDTHS):
            plant, held, null_histogram, independent = one_disclosure(
                number, ciphers, candidate_lists, anchors, shared, row["sources"][1], rng
            )
            assert plant >= row["ordered_pairs"] > 0
            per_side[width]["plant"][plant] += 1
            per_side[width]["held"][held] += 1
            per_side[width]["null"].update(null_histogram)
            audited[width] += independent
    results = {}
    for width, data in per_side.items():
        row = {name: summaries(counter) for name, counter in data.items()}
        assert row["plant"]["cases"] == fixture["available"]
        row["audited_shuffles"] = audited[width]
        row["passes"] = (
            10 * row["plant"]["1_to_10"] >= 9 * row["plant"]["cases"]
            and 20 * row["held"]["empty"] >= 19 * row["held"]["cases"]
            and 20 * row["null"]["empty"] >= 19 * row["null"]["cases"]
        )
        results[width] = row
    return results


def section_hash():
    note = (ROOT / "notes/work/WORK_W072.md").read_text(encoding="utf-8")
    section = note.split("### Follow-up 9", 1)[1]
    section = section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    return hashlib.sha256(section.strip().encode()).hexdigest()


def main():
    start_utc, start = W012.utc(), time.monotonic()
    work = ROOT / "results/work/W072"
    prior = work / "joint.json"
    baseline = json.loads(prior.read_text(encoding="utf-8"))
    rng = random.Random(SEED)
    for (labels, shared, other), expected in SLOT_FIT.items():
        assert expected == (shared <= other <= 3 - labels + shared)
    inputs, results = {}, {}
    for language, path in W012.CORPORA.items():
        row = measure(language, path, inputs, baseline["books"][language], rng)
        results[language] = row
        print(language, row, flush=True)
    receipt = {
        "work_item": "W072", "stage": "joint-one-overlap-mask",
        "started_utc": start_utc, "finished_utc": W012.utc(),
        "elapsed_seconds": round(time.monotonic() - start, 6),
        "command": "python3 -B scripts/work/W072/one_mask.py",
        "inputs": inputs, "prior_receipt_sha256": digest(prior),
        "protocol_sha256": section_hash(),
        "scripts": {path.name: digest(path) for path in (Path(__file__), HERE / "redacted_chart.py", HERE / "joint.py", HERE / "screen.py", HERE / "replay.py")},
        "seed": SEED, "finite_slot_checks": len(SLOT_FIT), "books": results,
    }
    (work / "one_mask.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
