"""Finite two-encoding copy probabilities under the W072 homophone law."""

import hashlib
import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path

from census import SHAPES, cap_probability, compatible_patterns, patterns, proposal_numerator, shape
from neighbors import edge_code, pattern_code, source_patterns
from replay import direct_matches
from screen import HERE, POP_COUNT, ROOT, WIDTHS, W012, RichIndex, book, digest, eligible

MINIMUM_COPY_PROBABILITY = 0.1
MINIMUM_RATIO = 5


def unordered_crosses(values):
    total = 0.0
    cross_terms = []
    for value in values:
        cross_terms.append(total * value)
        total += value
    return 2 * math.fsum(cross_terms)


def ordered_crosses(values):
    cross = math.fsum(values) ** 2 - math.fsum(value ** 2 for value in values)
    replayed = unordered_crosses(values)
    assert math.isclose(cross, replayed, rel_tol=2e-11, abs_tol=1e-18)
    return replayed


def replay_renamed(windows, pattern, width, index, caps):
    labels = list(range(width))
    for a, b in pattern:
        labels[b] = a
    renamed = tuple((17 * glyph + 19) % 83 for glyph in labels)
    witness = direct_matches(windows, tuple(labels))
    alternate = direct_matches(windows, renamed)
    assert witness == alternate
    assert set(witness) == set(index.words(index.allowed(*pattern)))
    assert len(witness) == caps


def evaluate(windows, source_lines, width, reference):
    corpus = RichIndex(windows, width)
    distinct = Counter(record[2] for record in source_lines)
    priors = {text: count / len(source_lines) for text, count in distinct.items()}
    menu = list(patterns(width))
    by_shape = Counter(map(shape, menu))
    masses = defaultdict(list)
    same_terms = defaultdict(list)
    accepted_terms = []
    accepted_mixture = []
    shape_shuffled = []
    for text, prior in priors.items():
        events = dict(compatible_patterns(text))
        packed = {
            pattern_code(edge_code(a, b) for a, b in pattern): weight
            for pattern, weight in events.items()
        }
        check = list(source_patterns(text, 2))
        assert dict(check) == packed and len(check) == len(packed)
        numerator = sum(events.values())
        assert numerator == proposal_numerator(text)
        admitted = cap_probability(numerator, width)
        accepted_terms.append(prior * admitted * admitted)
        accepted_mixture.append(prior * admitted)
        if not numerator:
            continue
        shape_masses = Counter()
        for pattern, weight in events.items():
            conditional = admitted * (weight / numerator)
            shape_masses[shape(pattern)] += conditional
            same_terms[pattern].append(prior * conditional ** 2)
            masses[pattern].append(prior * conditional)
        shape_shuffled.append(
            prior * sum(shape_masses[name] ** 2 / by_shape[name] for name in SHAPES)
        )

    same_admitted = math.fsum(accepted_terms)
    same_collision = math.fsum(math.fsum(values) for values in same_terms.values())
    diff_admitted = ordered_crosses(accepted_mixture)
    diff_prior = ordered_crosses(list(priors.values()))
    diff_collision = math.fsum(ordered_crosses(values) for values in masses.values())
    shuffled_collision = math.fsum(shape_shuffled)

    shortlisted_collision = 0.0
    histograms = {name: Counter() for name in SHAPES}
    rename_checks = 0
    by_shape_seen = Counter()
    for pattern in menu:
        cap = POP_COUNT(corpus.allowed(*pattern))
        name = shape(pattern)
        histograms[name][cap] += 1
        by_shape_seen[name] += 1
        if by_shape_seen[name] <= 12:
            replay_renamed(windows, pattern, width, corpus, cap)
            rename_checks += 1
        if pattern in same_terms and eligible(cap):
            shortlisted_collision += math.fsum(same_terms[pattern])
    for name in SHAPES:
        histogram = {str(n): count for n, count in histograms[name].items()}
        assert histogram == reference["null"]["by_shape"][name]["distinct_count_histogram"]
    same_cond = same_collision / same_admitted
    unrelated_cond = diff_collision / diff_admitted
    shuffle_cond = shuffled_collision / same_admitted
    return {
        "source_lines": len(source_lines), "distinct_sources": len(priors),
        "patterns_with_positive_copy_mass": len(same_terms),
        "two_admissions_same_source": same_admitted,
        "same_source_two_admissions_and_equal_pattern": same_collision,
        "same_source_match_conditional_on_two_admissions": same_cond,
        "different_sources_two_admissions": diff_admitted / diff_prior,
        "different_sources_two_admissions_and_equal_pattern": diff_collision / diff_prior,
        "different_sources_match_conditional_on_two_admissions": unrelated_cond,
        "same_source_shuffle_match_conditional_on_two_admissions": shuffle_cond,
        "exchangeable_chartrename_checks": rename_checks,
        "copy_1_to_10_conditional_on_equal_pattern": shortlisted_collision / same_collision,
        "copy_1_to_10_per_planned_pair": shortlisted_collision,
        "minimum_effect_passed": same_cond >= MINIMUM_COPY_PROBABILITY and (
            same_cond >= MINIMUM_RATIO * max(unrelated_cond, shuffle_cond)
        ),
    }


def section_hash():
    note = (ROOT / "notes/work/WORK_W072.md").read_text(encoding="utf-8")
    section = note.split("### Follow-up 7", 1)[1]
    section = section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    return hashlib.sha256(section.strip().encode()).hexdigest()


def main():
    start_utc, start = W012.utc(), time.monotonic()
    work = ROOT / "results/work/W072"
    prior = work / "census.json"
    baseline = json.loads(prior.read_text(encoding="utf-8"))
    inputs = {}
    books = {}
    for language, path in W012.CORPORA.items():
        windows, sources, _ = book(language, path, inputs)
        books[language] = {}
        for width in WIDTHS:
            reference = baseline["books"][language]["widths"][str(width)]
            row = evaluate(windows[width], sources[width], width, reference)
            books[language][width] = row
            print(language, width, row, flush=True)
    receipt = {
        "work_item": "W072", "stage": "isomorphic-copy-probability",
        "started_utc": start_utc, "finished_utc": W012.utc(),
        "elapsed_seconds": round(time.monotonic() - start, 6),
        "command": "python3 -B scripts/work/W072/copy_probability.py",
        "inputs": inputs, "prior_receipt_sha256": digest(prior),
        "protocol_sha256": section_hash(),
        "scripts": {path.name: digest(path) for path in (Path(__file__), HERE / "neighbors.py", HERE / "screen.py", HERE / "census.py", HERE / "replay.py")},
        "books": books,
    }
    (work / "copy_probability.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
