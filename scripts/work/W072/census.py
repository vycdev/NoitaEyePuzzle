"""Enumerate the complete W072 equality-pattern space and exact source occupancy."""

import hashlib
import itertools
import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path

from replay import audit_book
from screen import CAP, HERE, POP_COUNT, ROOT, WIDTHS, W012, RichIndex, book, digest, eligible

SHAPES = ("triple", "two_pairs")
FALLING = (1, 3, 6, 6)


def patterns(width):
    for i, j, k in itertools.combinations(range(width), 3):
        if j - i > 1 and k - j > 1:
            yield ((i, j), (i, k))
    for a, b, c, d in itertools.combinations(range(width), 4):
        if b - a > 1 and d - c > 1:
            yield ((a, b), (c, d))
        if c - a > 1 and d - b > 1:
            yield ((a, c), (b, d))
        if d - a > 1 and c - b > 1:
            yield ((a, d), (b, c))


def shape(pattern):
    return "triple" if pattern[0][0] == pattern[1][0] else "two_pairs"


def expected_shapes(width):
    adjacent = width - 1
    disjoint_adjacent_choices = math.comb(adjacent, 2) - (width - 2)
    return {
        "triple": math.comb(width - 2, 3),
        "two_pairs": (
            3 * math.comb(width, 4)
            - adjacent * math.comb(width - 2, 2)
            + disjoint_adjacent_choices
        ),
    }


def positions_by_letter(text):
    positions = defaultdict(list)
    for position, letter in enumerate(text):
        positions[letter].append(position)
    return positions


def compatible_patterns(text):
    """Emit labels-first equality constraints by walking the source letter groups."""
    positions = positions_by_letter(text)
    overfull = Counter({
        letter: len(sites) - 3 for letter, sites in positions.items() if len(sites) > 3
    })
    deficit = sum(overfull.values())
    if deficit > 2:
        return

    def weight(reductions):
        return math.prod(
            FALLING[len(sites) - reductions[letter]]
            for letter, sites in positions.items()
        )

    pairs = {
        letter: [(a, b) for a, b in itertools.combinations(sites, 2) if b - a > 1]
        for letter, sites in positions.items() if len(sites) >= 2
    }
    for letter, options in pairs.items():
        if overfull and (len(overfull) != 1 or letter not in overfull):
            continue
        multiplicity = weight(Counter({letter: 2})) if len(positions[letter]) >= 3 else 0
        for a, b, c in itertools.combinations(positions[letter], 3):
            if b - a > 1 and c - b > 1:
                yield ((a, b), (a, c)), multiplicity
        for (a, b), (c, d) in itertools.combinations(options, 2):
            if a != c and b != c and b != d:
                yield ((a, b), (c, d)), multiplicity

    for left, right in itertools.combinations(pairs, 2):
        if (
            deficit and (any(excess == 2 for excess in overfull.values())
                         or any(letter not in (left, right) for letter in overfull))
        ):
            continue
        multiplicity = weight(Counter((left, right)))
        for first in pairs[left]:
            for second in pairs[right]:
                yield tuple(sorted((first, second))), multiplicity


def occupancy_by_letter(sites):
    """Count proper three-tag assignments by number of repeated positions."""
    size = len(sites)
    runs = 1 + sum(b - a != 1 for a, b in zip(sites, sites[1:]))
    edges = size - runs
    occupancy = {}
    for used in range(max(1, size - 2), min(3, size) + 1):
        onto = sum(
            (-1) ** (used - subset) * math.comb(used, subset)
            * subset ** runs * (subset - 1) ** edges
            for subset in range(1, used + 1)
        )
        occupancy[size - used] = math.comb(3, used) * onto
    return occupancy


def proposal_numerator(text):
    """Compute exact proposal weight without constructing any patterns."""
    current = [1, 0, 0]
    for sites in positions_by_letter(text).values():
        next_counts = [0, 0, 0]
        for lost, count in occupancy_by_letter(sites).items():
            for previous in range(3 - lost):
                next_counts[previous + lost] += current[previous] * count
        current = next_counts
        if not any(current):
            return 0
    return current[2]


def cap_probability(numerator, width):
    p = numerator / (3 ** width)
    return -math.expm1(CAP * math.log1p(-p)) if 0 < p < 1 else float(p)


def stats(values):
    ordered = sorted(values)
    size = len(ordered)
    return {
        "min": ordered[0], "p05": ordered[math.ceil(0.05 * size) - 1],
        "median": ordered[math.ceil(0.5 * size) - 1],
        "p95": ordered[math.ceil(0.95 * size) - 1], "max": ordered[-1],
        "mean": math.fsum(ordered) / size,
    }


def validate_tiny():
    tested, assignments = 0, 0
    for width in range(3, 8):
        for letters in itertools.product("AB", repeat=width):
            text = "".join(letters)
            expected = Counter()
            for tags in itertools.product(range(3), repeat=width):
                assignments += 1
                cipher = tuple(zip(letters, tags))
                if any(a == b for a, b in zip(cipher, cipher[1:])) or len(set(cipher)) != width - 2:
                    continue
                edges = tuple(sorted(
                    (cipher.index(label), pos) for pos, label in enumerate(cipher)
                    if cipher.index(label) < pos
                ))
                expected[edges] += 1
            computed = list(compatible_patterns(text))
            assert len(dict(computed)) == len(computed)
            assert dict(computed) == expected, text
            assert proposal_numerator(text) == sum(expected.values())
            tested += 1
    return {"source_strings": tested, "enumerated_tag_assignments": assignments}


def bitset_tables(windows, menu, width):
    index = RichIndex(windows, width)
    extra_placements = [
        text for text, count in windows.items() for _ in range(count - 1)
    ]
    extra_index = RichIndex(extra_placements, width)
    distinct = [POP_COUNT(index.allowed(*p)) for p in menu]
    total = [
        count + POP_COUNT(extra_index.allowed(*p))
        for p, count in zip(menu, distinct)
    ]
    return distinct, total


def text_first_tables(windows, menu, sources):
    menu_index = {pair: i for i, pair in enumerate(menu)}
    distinct, total = [0] * len(menu), [0] * len(menu)
    source_weight = {}
    for text, occurrences in windows.items():
        root = {}
        for pair, weight in compatible_patterns(text):
            i = menu_index[pair]
            distinct[i] += 1
            total[i] += occurrences
            if text in sources:
                assert i not in root
                root[i] = weight
        if text in sources:
            source_weight[text] = root
    return distinct, total, source_weight


def source_stats(sources, corpus_counts, likelihoods, width):
    positive_q = []
    accepted = []
    accepted_and_small = []
    roundtrips = 0
    accepted_sources = 0
    for text, occurrences in sources.items():
        weights = likelihoods[text]
        numerator = sum(weights.values())
        assert numerator == proposal_numerator(text), (text, numerator)
        roundtrips += 1
        acceptance = cap_probability(numerator, width)
        p_small = 0
        if numerator:
            accepted_sources += occurrences
            positive_q.extend([numerator / (3 ** width)] * occurrences)
            eligible_weight = sum(
                multiplicity for index, multiplicity in weights.items()
                if eligible(corpus_counts[index])
            )
            p_small = acceptance * eligible_weight / numerator
        accepted.extend([acceptance] * occurrences)
        accepted_and_small.extend([p_small] * occurrences)
    return {
        "source_lines": len(accepted),
        "source_lines_possible": accepted_sources,
        "distinct_source_texts_replayed_by_occupancy": roundtrips,
        "positive_single_proposal_probability": stats(positive_q),
        "expected_accepted_at_cap": math.fsum(accepted) / len(accepted),
        "expected_accepted_with_1_to_10": math.fsum(accepted_and_small) / len(accepted),
        "conditional_1_to_10_given_accepted": math.fsum(accepted_and_small) / math.fsum(accepted),
    }


def null_stats(menu, counts, placements, realized_shapes):
    by_shape = {}
    for name in SHAPES:
        ids = [i for i, pair in enumerate(menu) if shape(pair) == name]
        arr = [counts[i] for i in ids]
        freq = Counter(arr)
        minimum = min(arr)
        by_shape[name] = {
            "patterns": len(arr), "distinct_candidates": stats(arr),
            "candidate_placements": stats([placements[i] for i in ids]),
            "empty": freq[0], "1_to_10": sum(freq[i] for i in range(1, 11)),
            "above_10": sum(freq[i] for i in freq if i > 10),
            "first_minimum_pattern": menu[next(i for i in ids if counts[i] == minimum)],
            "distinct_count_histogram": dict(sorted(freq.items())),
        }
    draws = sum(realized_shapes.values())
    conditional = None
    if draws:
        conditional = sum(
            realized_shapes[name] * by_shape[name]["1_to_10"] / by_shape[name]["patterns"]
            for name in SHAPES
        ) / draws
    return {
        "by_shape": by_shape,
        "realized_shapes": realized_shapes,
        "eligible_null_fraction_at_realized_shape_mix": conditional,
    }


def section_hash():
    note = (ROOT / "notes/work/WORK_W072.md").read_text(encoding="utf-8")
    section = note.split("### Follow-up 1", 1)[1]
    section = section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    return hashlib.sha256(section.strip().encode()).hexdigest()


def main():
    start_utc, start = W012.utc(), time.monotonic()
    prior_path = ROOT / "results/work/W072/primary.json"
    prior = json.loads(prior_path.read_text(encoding="utf-8"))
    inputs = {}
    result = {}
    tiny = validate_tiny()
    menu_by_width = {width: list(patterns(width)) for width in WIDTHS}
    for width, menu in menu_by_width.items():
        assert len(menu) == len(set(menu))
        assert Counter(map(shape, menu)) == expected_shapes(width)

    for language, path in W012.CORPORA.items():
        windows, sources, _ = book(language, path, inputs)
        independent = audit_book(language, ROOT / path, WIDTHS)
        outputs = {}
        for width, menu in menu_by_width.items():
            source_counts = Counter(rec[2] for rec in sources[width])
            distinct, total = bitset_tables(windows[width], menu, width)
            check_d, check_t, likelihoods = text_first_tables(
                independent["windows"][width], menu, source_counts
            )
            assert (distinct, total) == (check_d, check_t)
            assert source_counts == Counter(rec[2] for rec in independent["sources"][width])
            primary_sample = prior["books"][language]["widths"][str(width)]["samples"]
            realized = Counter()
            menu_index = {pair: i for i, pair in enumerate(menu)}

            def pattern_id(edges):
                return menu_index[tuple(map(tuple, sorted(edges)))]
            for sample in primary_sample:
                if sample["cipher"] is None:
                    continue
                index = pattern_id(sample["pattern"])
                assert distinct[index] == sample["candidate_counts"]["distinct"]
                assert total[index] == sample["candidate_counts"]["placements"]
                realized[shape(menu[index])] += 1
                for edges, count, placements, _ in sample["nulls"]:
                    index = pattern_id(edges)
                    assert distinct[index] == count and total[index] == placements
            outputs[width] = {
                "patterns_audited": len(menu),
                "source": source_stats(source_counts, distinct, likelihoods, width),
                "null": null_stats(menu, distinct, total, realized),
            }
        result[language] = {
            "widths": outputs,
            "balanced_expected_accepted_with_1_to_10": (
                sum(row["source"]["expected_accepted_with_1_to_10"] for row in outputs.values()) / 2
            ),
        }
    receipt = {
        "work_item": "W072", "stage": "exact-census",
        "started_utc": start_utc, "finished_utc": W012.utc(),
        "elapsed_seconds": round(time.monotonic() - start, 6),
        "command": "python3 -B scripts/work/W072/census.py",
        "inputs": inputs, "prior_receipt_sha256": digest(prior_path),
        "protocol_sha256": section_hash(),
        "scripts": {path.name: digest(path) for path in (Path(__file__), HERE / "screen.py", HERE / "replay.py")},
        "shape_counts": {width: expected_shapes(width) for width in WIDTHS},
        "tiny_controls": tiny, "books": result,
    }
    output = ROOT / "results/work/W072/census.json"
    output.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    for language, row in result.items():
        print(language, row["balanced_expected_accepted_with_1_to_10"])
        for width, fields in row["widths"].items():
            print(width, fields["source"], fields["null"]["eligible_null_fraction_at_realized_shape_mix"])
    print(f'Total seconds: {receipt["elapsed_seconds"]:.3f}')


if __name__ == "__main__":
    main()
