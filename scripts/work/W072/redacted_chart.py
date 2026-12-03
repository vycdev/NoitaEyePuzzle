"""Measure the information in shared membership without matching label identities."""

import hashlib
import itertools
import json
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

from joint import NULLS_PER_AVAILABLE_PAIR, local_matches, observable_labels
from replay import audit_book
from screen import HERE, ROOT, WIDTHS, W012, RichIndex, book, digest, eligible

SEED = 720081


def slot_choices(left, right):
    left_slots = set(range(left))
    return {len(left_slots.intersection(choice)) for choice in itertools.combinations(range(3), right)}


INTERSECTIONS = {(l, r): slot_choices(l, r) for l in range(4) for r in range(4)}


def counts_at(text, coordinates):
    return Counter(text[pos] for pos in coordinates)


def interval_contains(left, right, shared):
    letters = left.keys() | right.keys()
    lo = sum(max(0, left[a] + right[a] - 3) for a in letters)
    hi = sum(min(left[a], right[a]) for a in letters)
    return lo <= shared <= hi


def enumerated_count(left, right, shared):
    possibilities = 1
    for letter in left.keys() | right.keys():
        counts = INTERSECTIONS[left[letter], right[letter]]
        combined = 0
        for count in counts:
            combined |= possibilities << count
        possibilities = combined
    return bool(possibilities & (1 << shared))


def classify_counts(x, y, shared):
    hits = set()
    for (left, left_counts), (right, right_counts) in itertools.product(x, y):
        legal = interval_contains(left_counts, right_counts, shared)
        assert legal == enumerated_count(left_counts, right_counts, shared)
        if legal:
            hits.add((left, right))
    return hits


def left_index(x, marked):
    index = defaultdict(list)
    for text, counts in x:
        shared = counts_at(text, marked)
        key = tuple(sorted(shared.items()))
        index[key].append((text, counts))
    return index


def classify_masks(left, y, marked):
    result = set()
    for text, counts in y:
        shared = counts_at(text, marked)
        key = tuple(sorted(shared.items()))
        for candidate, left_counts in left.get(key, ()):
            if all(count + counts[letter] - shared[letter] <= 3 for letter, count in left_counts.items()):
                result.add((candidate, text))
    return result


def direct_mask(left_texts, right_texts, all_left, left_mask, all_right, right_mask):
    left_classes = [
        (text, sorted(text[i] for i in left_mask), [text[i] for i in all_left])
        for text in left_texts
    ]
    right_unmarked = [i for i in all_right if i not in right_mask]
    right_classes = [
        (text, sorted(text[i] for i in right_mask), [text[i] for i in right_unmarked])
        for text in right_texts
    ]
    result = set()
    for (left, l_members, l_all), (right, r_members, r_private) in itertools.product(left_classes, right_classes):
        if l_members == r_members and max(Counter(l_all + r_private).values()) <= 3:
            result.add((left, right))
    return result


def finite_checks():
    tests = 0
    for coordinates in itertools.product(range(4), repeat=6):
        left = Counter(dict(zip("ABC", coordinates[:3])))
        right = Counter(dict(zip("ABC", coordinates[3:])))
        for overlap in range(10):
            assert interval_contains(left, right, overlap) == enumerated_count(left, right, overlap)
            tests += 1
    return tests


def summaries(histogram):
    return {
        "cases": sum(histogram.values()),
        "empty": histogram[0],
        "unique": histogram[1],
        "1_to_10": sum(count for n, count in histogram.items() if eligible(n)),
        "above_10": sum(count for n, count in histogram.items() if n > 10),
    }


def run_edition(language, path, inputs, fixture, rng):
    windows, _, _ = book(language, path, inputs)
    audit = audit_book(language, ROOT / path, WIDTHS)
    assert windows == audit["windows"]
    index = {width: RichIndex(windows[width], width) for width in WIDTHS}
    cache = {width: {} for width in WIDTHS}
    results = {name: Counter() for name in ("count", "mask")}
    withheld = {name: Counter() for name in results}
    null = Counter()
    independent_shuffles = 0
    for row in fixture["cases"]:
        if "ciphers" not in row:
            continue
        x, y = row["ciphers"]
        true_x, true_y = row["sources"]
        left_texts = local_matches(index[25], audit["windows"][25], x, cache[25])
        right_texts = local_matches(index[26], audit["windows"][26], y, cache[26])
        x_anchor, y_anchor = observable_labels(x), observable_labels(y)
        shared = x_anchor.keys() & y_anchor.keys()
        left_mask = {x_anchor[glyph] for glyph in shared}
        right_mask = {y_anchor[glyph] for glyph in shared}
        x_positions, y_positions = sorted(x_anchor.values()), sorted(y_anchor.values())
        x_rows = [(text, counts_at(text, x_positions)) for text in left_texts]
        y_rows = [(text, counts_at(text, y_positions)) for text in right_texts]
        masked_left = left_index(x_rows, left_mask)
        with_count = classify_counts(x_rows, y_rows, len(shared))
        with_mask = classify_masks(masked_left, y_rows, right_mask)
        assert with_mask == direct_mask(left_texts, right_texts, x_positions, left_mask, y_positions, right_mask)
        assert (true_x, true_y) in with_mask and with_mask <= with_count
        results["count"][len(with_count)] += 1
        results["mask"][len(with_mask)] += 1

        held_right = [text for text in right_texts if text != true_y]
        held_y = [(text, counts) for text, counts in y_rows if text != true_y]
        held_mask = classify_masks(masked_left, held_y, right_mask)
        assert held_mask == direct_mask(left_texts, held_right, x_positions, left_mask, y_positions, right_mask)
        independently_withheld = classify_counts(x_rows, held_y, len(shared))
        assert independently_withheld == {(a, b) for a, b in with_count if b != true_y}
        withheld["count"][len(independently_withheld)] += 1
        withheld["mask"][len(held_mask)] += 1

        multiplicity = Counter(y)
        classes = defaultdict(list)
        for glyph, position in y_anchor.items():
            classes[multiplicity[glyph]].append(position)
        for draw in range(NULLS_PER_AVAILABLE_PAIR):
            changed = set()
            for group in classes.values():
                changed.update(rng.sample(group, len(right_mask.intersection(group))))
            matches = classify_masks(masked_left, y_rows, changed)
            if draw % 32 == 0:
                assert matches == direct_mask(left_texts, right_texts, x_positions, left_mask, y_positions, changed)
                independent_shuffles += 1
            null[len(matches)] += 1

    results = {key: summaries(value) for key, value in results.items()}
    withheld = {key: summaries(value) for key, value in withheld.items()}
    assert results["mask"]["cases"] == fixture["available"]
    null_table = summaries(null)
    mask_passed = (
        10 * results["mask"]["1_to_10"] >= 9 * fixture["available"]
        and 20 * withheld["mask"]["empty"] >= 19 * fixture["available"]
        and 20 * null_table["empty"] >= 19 * null_table["cases"]
    )
    return {
        "plants": results, "withheld": withheld, "membership_shuffles": null_table,
        "replayed_mask_shuffles": independent_shuffles,
        "count_only_matched_null_identical_by_construction": True,
        "membership_tool_rule_passed": mask_passed,
    }


def section_hash():
    note = (ROOT / "notes/work/WORK_W072.md").read_text(encoding="utf-8")
    section = note.split("### Follow-up 8", 1)[1]
    section = section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    return hashlib.sha256(section.strip().encode()).hexdigest()


def main():
    utc, t0 = W012.utc(), time.monotonic()
    work = ROOT / "results/work/W072"
    prior = work / "joint.json"
    baseline = json.loads(prior.read_text(encoding="utf-8"))
    rng = random.Random(SEED)
    controls = finite_checks()
    inputs, results = {}, {}
    for language, path in W012.CORPORA.items():
        row = run_edition(language, path, inputs, baseline["books"][language], rng)
        results[language] = row
        print(language, row, flush=True)
    receipt = {
        "work_item": "W072", "stage": "joint-redacted-chart",
        "started_utc": utc, "finished_utc": W012.utc(),
        "elapsed_seconds": round(time.monotonic() - t0, 6),
        "command": "python3 -B scripts/work/W072/redacted_chart.py",
        "inputs": inputs, "prior_receipt_sha256": digest(prior),
        "protocol_sha256": section_hash(),
        "scripts": {path.name: digest(path) for path in (Path(__file__), HERE / "joint.py", HERE / "screen.py", HERE / "replay.py")},
        "seed": SEED, "finite_capacity_checks": controls, "books": results,
    }
    (work / "redacted_chart.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
