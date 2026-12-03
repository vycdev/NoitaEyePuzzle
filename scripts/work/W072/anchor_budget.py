"""Measure how many genuine cross-window label ties make the crib filter selective."""

import hashlib
import itertools
import json
import random
import time
from collections import Counter
from pathlib import Path

from joint import NULLS_PER_AVAILABLE_PAIR, chart_window, local_matches, observable_labels, relabeled_inverse
from replay import audit_book
from screen import CAP, HERE, ROOT, WIDTHS, W012, RichIndex, book, digest, eligible, plant

RANKS = (0, 1, 2, 3, 4, 5, 6, 8)
PLANNED = 640
SEEDS = dict(zip(("source", "tags", "chart", "order", "null"), range(720051, 720056)))


def projected_rows(texts, anchors):
    return [("".join(text[position] for position in anchors), text) for text in texts]


def left_prefix_counts(left_rows):
    return {k: Counter(word[:k] for word, _ in left_rows) for k in RANKS}


def prefix_lookup(left, right_projections):
    counts = dict.fromkeys(RANKS, 0)
    for signature in right_projections:
        for k in RANKS:
            counts[k] += left[k][signature[:k]]
    return counts


def direct_prefix(left_texts, right_texts, left_coords, right_coords):
    lengths = Counter()
    sites = list(zip(left_coords, right_coords))
    for first, second in itertools.product(left_texts, right_texts):
        consistent = 0
        for i, j in sites:
            if first[i] != second[j]:
                break
            consistent += 1
        lengths[consistent] += 1
    return {k: sum(count for n, count in lengths.items() if n >= k) for k in RANKS}


def reserve_pair(rng, left_pool, right_pool, excluded):
    for _ in range(CAP):
        left = rng.choice(left_pool)
        right = rng.choice(right_pool[left[0]])
        line_pair = left[1], right[1]
        if line_pair not in excluded:
            excluded.add(line_pair)
            return left, right
    raise RuntimeError("Frozen source pair sampling cap reached")


def measure(language, path, prior_screen, prior_joint, rng, inputs):
    windows, all_sources, _ = book(language, path, inputs)
    independent = audit_book(language, ROOT / path, WIDTHS)
    assert windows == independent["windows"] and all_sources == independent["sources"]
    prior_lines = {
        row["line"]
        for width in WIDTHS for row in prior_screen["books"][language]["widths"][str(width)]["samples"]
    }
    blocked = {
        tuple(row["lines"]) for row in prior_joint["books"][language]["cases"]
    }
    left_pool = [record for record in all_sources[25] if record[1] not in prior_lines]
    right_pool = {
        rune: [
            record for record in all_sources[26] if record[0] != rune and record[1] not in prior_lines
        ]
        for rune in range(26, 51)
    }
    letters = {letter for source_list in all_sources.values() for _, _, text in source_list for letter in text}
    slots = [(letter, tag) for letter in W012.ALPHABET if letter in letters for tag in range(3)]
    index = {width: RichIndex(windows[width], width) for width in WIDTHS}
    cache = {width: {} for width in WIDTHS}
    plant_targets = {k: Counter() for k in RANKS}
    null_targets = {k: Counter() for k in RANKS}
    withheld_targets = {k: Counter() for k in RANKS}
    held_cases, common_cohort, audited_shuffles = 0, 0, 0
    full_source_pairs, cohort_lines, overlap_sizes = [], [], Counter()

    for _ in range(PLANNED):
        left, right = reserve_pair(rng["source"], left_pool, right_pool, blocked)
        full_source_pairs.append([left[1], right[1]])
        x_raw, xa, _ = plant(rng["tags"], left[2], 25)
        y_raw, ya, _ = plant(rng["tags"], right[2], 26)
        if x_raw is None or y_raw is None:
            continue
        held_cases += 1
        chart = dict(zip(slots, rng["chart"].sample(range(83), len(slots))))
        x, y = chart_window(left[2], x_raw, chart), chart_window(right[2], y_raw, chart)
        x_anchor, y_anchor = observable_labels(x), observable_labels(y)
        shared = sorted(x_anchor.keys() & y_anchor.keys())
        overlap_sizes[len(shared)] += 1
        ties = rng["order"].sample(shared, len(shared))[:max(RANKS)]
        if len(ties) < max(RANKS):
            continue
        common_cohort += 1
        cohort_lines.append([left[1], right[1], xa, ya, ties])
        x_candidates = local_matches(index[25], independent["windows"][25], x, cache[25])
        y_candidates = local_matches(index[26], independent["windows"][26], y, cache[26])
        assert left[2] in x_candidates and right[2] in y_candidates
        a_sites = [x_anchor[glyph] for glyph in ties]
        b_sites = [y_anchor[glyph] for glyph in ties]
        a_rows = projected_rows(x_candidates, a_sites)
        a_table = left_prefix_counts(a_rows)
        y_rows = projected_rows(y_candidates, b_sites)
        assert all(left[2][i] == right[2][j] for i, j in zip(a_sites, b_sites))
        result = prefix_lookup(a_table, [signature for signature, _ in y_rows])
        assert result == direct_prefix(x_candidates, y_candidates, a_sites, b_sites)
        withheld = prefix_lookup(a_table, [sig for sig, text in y_rows if text != right[2]])
        y_withheld = [text for text in y_candidates if text != right[2]]
        assert withheld == direct_prefix(x_candidates, y_withheld, a_sites, b_sites)

        for k in RANKS:
            plant_targets[k][result[k]] += 1
            withheld_targets[k][withheld[k]] += 1
        multiplicity = Counter(y)
        classes = [
            [glyph for glyph in shared if multiplicity[glyph] == count]
            for count in sorted({multiplicity[glyph] for glyph in shared})
        ]
        for draw in range(NULLS_PER_AVAILABLE_PAIR):
            rotation = relabeled_inverse(rng["null"], classes)
            locations = [y_anchor[rotation[glyph]] for glyph in ties]
            projections = ["".join(text[site] for site in locations) for text in y_candidates]
            counts = prefix_lookup(a_table, projections)
            if draw == 0 or counts[max(RANKS)]:
                assert counts == direct_prefix(x_candidates, y_candidates, a_sites, locations)
                audited_shuffles += 1
            for k, count in counts.items():
                null_targets[k][count] += 1

    results = {}
    for k in RANKS:
        all_plant = plant_targets[k]
        false_matched = null_targets[k]
        false_withheld = withheld_targets[k]
        small = sum(count for size, count in all_plant.items() if eligible(size))
        assert not all_plant[0]
        all_nulls = sum(false_matched.values())
        assert all_nulls == common_cohort * NULLS_PER_AVAILABLE_PAIR
        assert common_cohort == sum(all_plant.values()) == sum(false_withheld.values())
        results[k] = {
            "plant_1_to_10": small,
            "plant_unique": all_plant[1],
            "planned_1_to_10_fraction": small / PLANNED,
            "shuffle_windows": all_nulls,
            "shuffle_nonempty": all_nulls - false_matched[0],
            "shuffle_1_to_10": sum(count for size, count in false_matched.items() if eligible(size)),
            "withheld_nonempty": common_cohort - false_withheld[0],
            "withheld_1_to_10": sum(count for size, count in false_withheld.items() if eligible(size)),
            "calibration_passed": (
                common_cohort >= 64 and 10 * small >= 9 * common_cohort
                and 20 * (all_nulls - false_matched[0]) <= all_nulls
                and 20 * (common_cohort - false_withheld[0]) <= common_cohort
            ),
        }
    return {
        "planned": PLANNED, "two_available": held_cases, "common_cohort": common_cohort,
        "shared_label_histogram": dict(sorted(overlap_sizes.items())),
        "settings": results, "audited_nulls": audited_shuffles,
        "cohort": cohort_lines, "ordered_line_pairs": full_source_pairs,
    }


def section_hash():
    note = (ROOT / "notes/work/WORK_W072.md").read_text(encoding="utf-8")
    section = note.split("### Follow-up 5", 1)[1]
    section = section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    return hashlib.sha256(section.strip().encode()).hexdigest()


def main():
    utc, t0 = W012.utc(), time.monotonic()
    work = ROOT / "results/work/W072"
    prior = {name: json.loads((work / name).read_text(encoding="utf-8")) for name in ("primary.json", "joint.json")}
    rng = {name: random.Random(seed) for name, seed in SEEDS.items()}
    inputs = {}
    results = {}
    for language, path in W012.CORPORA.items():
        row = measure(language, path, prior["primary.json"], prior["joint.json"], rng, inputs)
        results[language] = row
        print(language, row["two_available"], row["common_cohort"], row["settings"], flush=True)
    passing = [k for k in RANKS if all(book["settings"][k]["calibration_passed"] for book in results.values())]
    receipt = {
        "work_item": "W072", "stage": "joint-anchor-budget",
        "started_utc": utc, "finished_utc": W012.utc(),
        "elapsed_seconds": round(time.monotonic() - t0, 6),
        "command": "python3 -B scripts/work/W072/anchor_budget.py",
        "inputs": inputs, "prior_receipts": {name: digest(work / name) for name in prior},
        "protocol_sha256": section_hash(),
        "scripts": {path.name: digest(path) for path in (Path(__file__), HERE / "joint.py", HERE / "screen.py", HERE / "replay.py")},
        "seeds": SEEDS, "menu": RANKS, "passing_tie_counts": passing,
        "smallest_passing_tie_count": min(passing) if passing else None,
        "books": results,
    }
    (work / "anchor_budget.json").write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
