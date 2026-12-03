"""Bound the effect of coordinated tag choices and alternate source sampling."""

import hashlib
import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path

from census import SHAPES, cap_probability, compatible_patterns, patterns, proposal_numerator, shape
from neighbors import edge_code, pattern_code, source_patterns
from screen import HERE, POP_COUNT, ROOT, WIDTHS, W012, RichIndex, book, digest, eligible


def width_sensitivity(windows, sources, width, reference):
    corpus = RichIndex(windows, width)
    information = {}
    counts = {name: Counter() for name in SHAPES}
    for pattern in patterns(width):
        name = shape(pattern)
        count = POP_COUNT(corpus.allowed(*pattern))
        information[pattern] = name, eligible(count)
        counts[name][count] += 1
    null_by_shape = {}
    for name in SHAPES:
        baseline = reference["null"]["by_shape"][name]["distinct_count_histogram"]
        assert {str(count): n for count, n in counts[name].items()} == baseline
        small = sum(n for count, n in counts[name].items() if eligible(count))
        null_by_shape[name] = small / sum(counts[name].values())

    per_text = Counter(record[2] for record in sources)
    numerator_by_text = {}
    shape_mass = Counter()
    usable_mass = 0
    selectable_lines = 0
    possible_lines = 0
    for text, placements in per_text.items():
        events = dict(compatible_patterns(text))
        packed = {
            pattern_code(edge_code(a, b) for a, b in pattern): weight
            for pattern, weight in events.items()
        }
        check = list(source_patterns(text, 2))
        assert len(check) == len(packed) and dict(check) == packed
        numerator = sum(events.values())
        assert numerator == proposal_numerator(text)
        numerator_by_text[text] = numerator
        if numerator:
            possible_lines += placements
        weighted_eligible = 0
        for pattern, multiplicity in events.items():
            name, small = information[pattern]
            shape_mass[name] += placements * multiplicity
            if small:
                weighted_eligible += multiplicity
        if weighted_eligible:
            selectable_lines += placements
            usable_mass += placements * weighted_eligible

    total = sum(shape_mass.values())
    assert total == sum(per_text[text] * n for text, n in numerator_by_text.items())
    eligible_lines = len(sources)
    assert possible_lines == reference["source"]["source_lines_possible"]
    p_accept = cap_probability(total / eligible_lines, width)
    best = selectable_lines / eligible_lines
    best_null_case = min(null_by_shape.values())
    redraw_p_small = p_accept * usable_mass / total
    redraw_null = sum(shape_mass[name] * null_by_shape[name] for name in SHAPES) / total
    return {
        "source_lines": eligible_lines, "possible_lines": possible_lines,
        "distinct_source_texts_replayed": len(per_text),
        "lines_with_a_usable_pattern": selectable_lines,
        "deliberate_tag_selection_ceiling": best,
        "shape_null_fractions": null_by_shape,
        "deliberate_tag_null_lower_bound": best_null_case,
        "deliberate_tag_choice_can_reach_both": best >= .75 and best_null_case <= .05,
        "redraw_first_success_probability": p_accept,
        "redraw_1_to_10_rate": redraw_p_small,
        "redraw_null_1_to_10_rate": redraw_null,
        "redraw_reaches_both": redraw_p_small >= .75 and redraw_null <= .05,
    }, numerator_by_text


def paired_admission(sources, exclude, numerators):
    weighted = {
        width: [
            (rune, cap_probability(numerators[width][text], width))
            for rune, line, text in sources[width] if line not in exclude
        ]
        for width in WIDTHS
    }
    summed = {width: defaultdict(list) for width in WIDTHS}
    for width, records in weighted.items():
        for rune, probability in records:
            summed[width][rune].append(probability)
    averaged = {}
    for rune in summed[25]:
        complement = [p for other, p in weighted[26] if other != rune]
        averaged[rune] = math.fsum(complement) / len(complement)
    grouped = math.fsum(
        math.fsum(values) * averaged[rune] for rune, values in summed[25].items()
    ) / len(weighted[25])
    right_size = {
        rune: len(weighted[26]) - len(summed[26].get(rune, ())) for rune in summed[25]
    }
    direct = math.fsum(
        left_p * right_p / right_size[left_rune]
        for left_rune, left_p in weighted[25]
        for right_rune, right_p in weighted[26]
        if left_rune != right_rune
    ) / len(weighted[25])
    assert math.isclose(direct, grouped, rel_tol=1e-14)
    pair_count = sum(right_size[rune] for rune, _ in weighted[25])
    return {"expected_admitted_fraction": grouped, "ordered_line_pairs_summed": pair_count}


def section_hash():
    note = (ROOT / "notes/work/WORK_W072.md").read_text(encoding="utf-8")
    section = note.split("### Follow-up 6", 1)[1]
    section = section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    return hashlib.sha256(section.strip().encode()).hexdigest()


def main():
    utc, t0 = W012.utc(), time.monotonic()
    work = ROOT / "results/work/W072"
    prior = {name: json.loads((work / name).read_text(encoding="utf-8")) for name in ("primary.json", "census.json", "joint.json")}
    inputs = {}
    data = {}
    for language, path in W012.CORPORA.items():
        windows, sources, _ = book(language, path, inputs)
        proofs = {}
        widths = {}
        for width in WIDTHS:
            reference = prior["census.json"]["books"][language]["widths"][str(width)]
            widths[width], proofs[width] = width_sensitivity(windows[width], sources[width], width, reference)
        primary_lines = {
            row["line"]
            for width in WIDTHS
            for row in prior["primary.json"]["books"][language]["widths"][str(width)]["samples"]
        }
        pair = paired_admission(sources, primary_lines, proofs)
        pair["observed_admitted_fraction"] = (
            prior["joint.json"]["books"][language]["available"]
            / prior["joint.json"]["books"][language]["planned"]
        )
        data[language] = {"widths": widths, "joint_admission": pair}
        print(language, widths, pair, flush=True)
    receipt = {
        "work_item": "W072", "stage": "tag-choice-and-source-sensitivity",
        "started_utc": utc, "finished_utc": W012.utc(),
        "elapsed_seconds": round(time.monotonic() - t0, 6),
        "command": "python3 -B scripts/work/W072/sensitivity.py",
        "inputs": inputs, "prior_receipts": {name: digest(work / name) for name in prior},
        "protocol_sha256": section_hash(),
        "scripts": {path.name: digest(path) for path in (Path(__file__), HERE / "neighbors.py", HERE / "census.py", HERE / "screen.py")},
        "books": data,
    }
    (work / "sensitivity.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
