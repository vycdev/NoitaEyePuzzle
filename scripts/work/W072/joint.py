"""Measure whether a common synthetic chart resolves a pair of corpus cribs."""

import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

from replay import audit_book, direct_matches
from screen import HERE, ROOT, WIDTHS, W012, RichIndex, book, digest, edges, eligible, no_doubles, plant

PAIRS_PER_EDITION = 768
NULLS_PER_AVAILABLE_PAIR = 199
SEEDS = {"source": 720041, "tags": 720042, "chart": 720043, "null": 720044}


def observable_labels(glyphs):
    anchors = {}
    for site, glyph in enumerate(glyphs):
        anchors.setdefault(glyph, site)
    return anchors


def chart_window(source, tags, chart):
    shaped = tuple(chart[(letter, tag % 3)] for letter, tag in zip(source, tags))
    decode = {label: item for item, label in chart.items()}
    decoded = tuple(decode[label] for label in shaped)
    assert "".join(letter for letter, tag in decoded) == source
    assert tuple(tag for letter, tag in decoded) == tuple(n % 3 for n in tags)
    restored = tuple(chart[(letter, tag)] for letter, tag in decoded)
    assert restored == shaped and no_doubles(shaped) and len(set(shaped)) == len(shaped) - 2
    return shaped


def local_matches(index, audit_windows, ciphertext, cached):
    pattern = tuple(edges(ciphertext))
    if pattern not in cached:
        indexed = tuple(index.words(index.allowed(*pattern)))
        independent = direct_matches(audit_windows, ciphertext)
        assert set(indexed) == set(independent)
        cached[pattern] = indexed
    return cached[pattern]


def rows(candidates, anchors):
    result = []
    for text in candidates:
        map_to_letter = {label: text[site] for label, site in anchors.items()}
        result.append((text, map_to_letter, Counter(map_to_letter.values())))
    return result


def group_by_shared_letters(left_rows, shared):
    index = defaultdict(list)
    for text, letters, counts in left_rows:
        index["".join(letters[glyph] for glyph in shared)].append((text, counts))
    return index


def joined(left_by_key, right_rows, right_slots):
    accepted = set()
    for right_text, right_letters, right_counts in right_rows:
        key = "".join(right_letters[glyph] for glyph in right_slots)
        left_hits = left_by_key.get(key)
        if not left_hits:
            continue
        overlap = Counter(key)
        for left_text, left_counts in left_hits:
            if all(count + right_counts[a] - overlap[a] <= 3 for a, count in left_counts.items()):
                accepted.add((left_text, right_text))
    return accepted


def direct_join(left_texts, right_texts, x, y):
    """Check cross-window equal slots, then walk both physical recordings."""
    left_cells = {glyph: pos for pos, glyph in enumerate(x)}
    crosses = [(left_cells[glyph], j) for j, glyph in enumerate(y) if glyph in left_cells]
    matches = set()
    for left in left_texts:
        for right in right_texts:
            if not all(left[i] == right[j] for i, j in crosses):
                continue
            used = defaultdict(set)
            for letter, glyph in zip(left + right, x + y):
                used[letter].add(glyph)
            if all(len(glyphs) <= 3 for glyphs in used.values()):
                matches.add((left, right))
    return matches


def validate_join():
    x = (0, 1, 0, 2, 3, 5)
    y = (2, 8, 2, 7, 9, 6, 9)
    left_candidates = ("LALTEH", "LALEEH", "LALAAH")
    right_candidates = ("TATENON", "TCTENON", "ECEFEGE", "AZAAAQA")
    left_anchors, right_anchors = observable_labels(x), observable_labels(y)
    assert all(len(text) == len(y) for text in right_candidates)
    right_rows = rows(right_candidates, right_anchors)
    left_map = group_by_shared_letters(rows(left_candidates, left_anchors), (2,))
    result = joined(left_map, right_rows, (2,))
    assert result == direct_join(left_candidates, right_candidates, x, y)
    assert ("LALTEH", "TCTENON") in result
    assert ("LALAAH", "AZAAAQA") not in result
    return len(left_candidates) * len(right_candidates)


def relabeled_inverse(rng, classes):
    inverse = {}
    for original in classes:
        shuffled = list(original)
        rng.shuffle(shuffled)
        inverse.update(zip(shuffled, original))
    return inverse


def order_stat(values, fraction):
    ordered = sorted(values)
    rank = max(0, min(len(ordered) - 1, int(fraction * (len(ordered) - 1))))
    return ordered[rank]


def measure(language, path, inputs, prior, rng):
    windows, all_sources, _ = book(language, path, inputs)
    audit = audit_book(language, ROOT / path, WIDTHS)
    assert windows == audit["windows"] and all_sources == audit["sources"]
    prior_lines = {
        row["line"]
        for width in WIDTHS for row in prior["books"][language]["widths"][str(width)]["samples"]
    }
    sources = {
        width: [source for source in all_sources[width] if source[1] not in prior_lines]
        for width in WIDTHS
    }
    right_pool = {
        rune: [source for source in sources[26] if source[0] != rune]
        for rune in range(26, 51)
    }
    letters_seen = {letter for source_list in all_sources.values() for _, _, text in source_list for letter in text}
    slots = [(letter, tag) for letter in W012.ALPHABET if letter in letters_seen for tag in range(3)]
    index = {width: RichIndex(windows[width], width) for width in WIDTHS}
    cache = {width: {} for width in WIDTHS}
    output = []
    all_null_counts = Counter()
    heldout_counts = Counter()
    pair_counts = Counter()
    first_null_counts = Counter()
    audit_null = 0
    enrolled = Counter()
    overlaps = []
    for pair in range(1, PAIRS_PER_EDITION + 1):
        left = rng["source"].choice(sources[25])
        right = rng["source"].choice(right_pool[left[0]])
        assert left[0] != right[0] and left[1] not in prior_lines and right[1] not in prior_lines
        x_raw, xa, _ = plant(rng["tags"], left[2], 25)
        y_raw, ya, _ = plant(rng["tags"], right[2], 26)
        case = {
            "id": pair, "runes": [left[0], right[0]], "lines": [left[1], right[1]],
            "sources": [left[2], right[2]], "attempts": [xa, ya],
            "admitted": [x_raw is not None, y_raw is not None],
        }
        output.append(case)
        enrolled[tuple(case["admitted"])] += 1
        if x_raw is None or y_raw is None:
            continue

        chart = dict(zip(slots, rng["chart"].sample(range(83), len(slots))))
        x, y = chart_window(left[2], x_raw, chart), chart_window(right[2], y_raw, chart)
        x_words = local_matches(index[25], audit["windows"][25], x, cache[25])
        y_words = local_matches(index[26], audit["windows"][26], y, cache[26])
        x_anchor, y_anchor = observable_labels(x), observable_labels(y)
        shared = tuple(sorted(x_anchor.keys() & y_anchor.keys()))
        overlaps.append(len(shared))
        x_table = group_by_shared_letters(rows(x_words, x_anchor), shared)
        y_rows = rows(y_words, y_anchor)
        candidates = joined(x_table, y_rows, shared)
        original = direct_join(x_words, y_words, x, y)
        assert candidates == original and (left[2], right[2]) in candidates
        pair_counts[len(candidates)] += 1

        held_y = tuple(text for text in y_words if text != right[2])
        held_join = joined(x_table, [row for row in y_rows if row[0] != right[2]], shared)
        assert held_join == direct_join(x_words, held_y, x, y)
        heldout_counts[len(held_join)] += 1

        y_multiplicity = Counter(y)
        classes = [
            [glyph for glyph in shared if y_multiplicity[glyph] == count]
            for count in sorted({y_multiplicity[glyph] for glyph in shared})
        ]
        case_nulls = Counter()
        for draw in range(NULLS_PER_AVAILABLE_PAIR):
            inverse = relabeled_inverse(rng["null"], classes)
            right_slots = tuple(inverse[glyph] for glyph in shared)
            matches = joined(x_table, y_rows, right_slots)
            if draw == 0 or matches:
                translate = {old: new for new, old in inverse.items()}
                changed_y = tuple(translate.get(glyph, glyph) for glyph in y)
                assert Counter(changed_y) == y_multiplicity
                assert edges(changed_y) == edges(y)
                assert set(changed_y) & set(x) == set(shared)
                assert matches == direct_join(x_words, y_words, x, changed_y)
                audit_null += 1
            if draw == 0:
                first_null_counts[len(matches)] += 1
            case_nulls[len(matches)] += 1
        all_null_counts.update(case_nulls)
        case.update(
            ciphers=[x, y], shared_labels=len(shared), local_counts=[len(x_words), len(y_words)],
            ordered_pairs=len(candidates), withheld_pairs=len(held_join),
            shuffle_counts=dict(sorted(case_nulls.items())),
        )

    def levels(counts):
        return {
            "total": sum(counts.values()), "empty": counts[0],
            "1_to_10": sum(count for n, count in counts.items() if eligible(n)),
            "above_10": sum(count for n, count in counts.items() if n > 10),
            "histogram": dict(sorted(counts.items())),
        }

    available = enrolled[True, True]
    assert available == sum(pair_counts.values()) == sum(heldout_counts.values())
    true_hit = levels(pair_counts)
    shuffle = levels(all_null_counts)
    withheld = levels(heldout_counts)
    tool = (
        available >= 64 and 10 * true_hit["1_to_10"] >= 9 * available
        and 20 * shuffle["1_to_10"] <= shuffle["total"]
        and 20 * withheld["1_to_10"] <= withheld["total"]
    )
    return {
        "planned": len(output), "available": available,
        "enrolled_outcomes": {
            name: enrolled[a, b] for name, a, b in (
                ("both", True, True), ("left_only", True, False),
                ("right_only", False, True), ("neither", False, False),
            )
        },
        "all_truths_retained": True, "plant": true_hit, "matched_shuffle": shuffle,
        "first_shuffle_each_pair": levels(first_null_counts), "withheld_right": withheld,
        "source_pool_size_excluding_primary_lines": {width: len(pool) for width, pool in sources.items()},
        "source_chart_labels": len(slots),
        "replayed_nulls": audit_null, "replayed_local_patterns": {width: len(table) for width, table in cache.items()},
        "shared_labels": {
            "min": min(overlaps), "median": order_stat(overlaps, 0.5), "max": max(overlaps),
        },
        "conditional_tool_rule_passed": tool,
        "unconditional_yield_1_to_10": true_hit["1_to_10"] / len(output), "cases": output,
    }


def section_hash():
    note = (ROOT / "notes/work/WORK_W072.md").read_text(encoding="utf-8")
    section = note.split("### Follow-up 4", 1)[1]
    section = section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    return hashlib.sha256(section.strip().encode()).hexdigest()


def main():
    start_utc, start = W012.utc(), time.monotonic()
    toy = validate_join()
    primary_path = ROOT / "results/work/W072/primary.json"
    previous = json.loads(primary_path.read_text(encoding="utf-8"))
    rng = {kind: random.Random(seed) for kind, seed in SEEDS.items()}
    inputs = {}
    result = {}
    for language, path in W012.CORPORA.items():
        row = measure(language, path, inputs, previous, rng)
        result[language] = row
        print(language, {key: row[key] for key in ("available", "plant", "matched_shuffle",
                                                   "withheld_right", "conditional_tool_rule_passed")},
              flush=True)
    receipt = {
        "work_item": "W072", "stage": "joint-chart",
        "started_utc": start_utc, "finished_utc": W012.utc(),
        "elapsed_seconds": round(time.monotonic() - start, 6),
        "command": "python3 -B scripts/work/W072/joint.py",
        "inputs": inputs, "prior_receipt_sha256": digest(primary_path),
        "protocol_sha256": section_hash(),
        "scripts": {path.name: digest(path) for path in (Path(__file__), HERE / "screen.py", HERE / "replay.py")},
        "seeds": SEEDS, "null_draws_per_available_pair": NULLS_PER_AVAILABLE_PAIR,
        "tiny_candidate_pairs": toy, "books": result,
        "conditional_tool_rule_passed": all(row["conditional_tool_rule_passed"] for row in result.values()),
    }
    output = ROOT / "results/work/W072/joint.json"
    output.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
