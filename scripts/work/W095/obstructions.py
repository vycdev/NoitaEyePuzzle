#!/usr/bin/env python3
"""Certify unavoidable conflicts in the fixed W095 placements without guessing keys."""

from collections import Counter
import csv
from itertools import product
import json
from time import perf_counter

from screen import BODY_NAMES, CSV_NAMES, OUT, ROOT, STARTS, utc


def conflict_pairs(text, glyphs):
    return [
        (left, right)
        for right in range(len(text))
        for left in range(right)
        if (text[left] == text[right]) != (glyphs[left] == glyphs[right])
    ]


def greedy_cuts(conflicts):
    cuts, forcing_pairs = [], []
    for left, right in conflicts:
        if not cuts or cuts[-1] <= left:
            cuts.append(right)
            forcing_pairs.append((left, right))
    assert all(any(left < cut <= right for cut in cuts) for left, right in conflicts)
    assert all(previous[1] <= following[0]
               for previous, following in zip(forcing_pairs, forcing_pairs[1:]))
    return cuts, forcing_pairs


def same_shape(left, right):
    """Compare first occurrences directly in the two spans."""
    return all(left.index(a) == right.index(b) for a, b in zip(left, right))


def dynamic_cut_count(text, glyphs):
    best = [0] + [len(text)] * len(text)
    for left in range(len(text)):
        for end in range(left + 1, len(text) + 1):
            if not same_shape(text[left:end], glyphs[left:end]):
                break
            best[end] = min(best[end], best[left] + 1)
    return best[-1] - 1


def exhaustive_cut_count(text, glyphs):
    candidate = tuple(range(1, len(text)))
    best = len(candidate)
    for enabled in product((False, True), repeat=len(candidate)):
        count = sum(enabled)
        if count >= best:
            continue
        bounds = [0] + [cut for cut, use in zip(candidate, enabled) if use] + [len(text)]
        if all(same_shape(text[left:end], glyphs[left:end]) for left, end in zip(bounds, bounds[1:])):
            best = count
    return best


def consistent_without(text, glyphs, remove):
    forward, inverse = {}, {}
    for i, (letter, glyph) in enumerate(zip(text, glyphs)):
        if i == remove:
            continue
        old_glyph = forward.setdefault(letter, glyph)
        old_letter = inverse.setdefault(glyph, letter)
        if (old_glyph, old_letter) != (glyph, letter):
            return False
    return True


def common_positions(conflicts, width):
    candidates = set(range(width))
    for pair in conflicts:
        candidates.intersection_update(pair)
    return sorted(candidates)


def validate_tiny():
    tiny = Counter()
    for length in range(1, 7):
        words = tuple(product(range(2), repeat=length))
        for plain, glyphs in product(words, repeat=2):
            conflicts = conflict_pairs(plain, glyphs)
            cuts, _ = greedy_cuts(conflicts)
            assert len(cuts) == dynamic_cut_count(plain, glyphs) == exhaustive_cut_count(plain, glyphs)
            assert common_positions(conflicts, length) == [
                i for i in range(length) if consistent_without(plain, glyphs, i)
            ]
            tiny[length] += 1
    return tiny


def panels_from_directions():
    path = ROOT / "data/derived/trigrams.csv"
    cells = {key: {} for key in CSV_NAMES}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            a, b, c = map(int, row["digits_base5"])
            index = int(row["index"])
            cell = 25 * a + 5 * b + c
            assert cell == int(row["value"]) and index not in cells[row["message"]]
            cells[row["message"]][index] = cell
    for panel in cells.values():
        assert sorted(panel) == list(range(len(panel)))
    return {name: tuple(cells[key][i] for i in range(1, len(cells[key])))
            for name, key in zip(BODY_NAMES, CSV_NAMES)}


def analyze_receipt(corpus, snapshot):
    texts = {unit["name"]: unit["text"] for unit in snapshot["source_units"]}
    forms = {(name, arm): text if arm == "spaced" else text.replace(" ", "")
             for name, text in texts.items() for arm in ("spaced", "joined")}
    required_doubles = {
        "/".join(form): [(i, text[i]) for i in range(len(text) - 1) if text[i] == text[i + 1]]
        for form, text in forms.items()
    }
    output, aggregations = {}, {}
    for menu, data in snapshot["menus"].items():
        rows = data["valid_rows"]
        expected = {(name, arm, body, start) for (name, arm), text in forms.items()
                    for body, glyphs in corpus.items() for start in STARTS
                    if name.startswith("game-") == (menu == "primary") and start + len(text) <= len(glyphs)}
        assert expected == {tuple(row["row"]) for row in rows}
        assert len(expected) == len(rows)
        certificates, groups = [], {}
        for row in rows:
            name, arm, body, start = row["row"]
            text = forms[name, arm]
            glyphs = corpus[body][start:start+len(text)]
            assert list(glyphs) == row["glyphs"]
            conflicts = conflict_pairs(text, glyphs)
            assert len(conflicts) == row["disagreements"]
            assert (not conflicts) == row["exact"]
            cuts, forcing_pairs = greedy_cuts(conflicts)
            assert len(cuts) == dynamic_cut_count(text, glyphs)
            single_errors = common_positions(conflicts, len(text))
            assert single_errors == [i for i in range(len(text)) if consistent_without(text, glyphs, i)]
            required = [i for i, _ in required_doubles[f"{name}/{arm}"]]
            assert all((i, i + 1) in conflicts for i in required)
            certificates.append({
                "row": row["row"], "cuts": cuts, "forcing_pairs": forcing_pairs,
                "positions_covering_all_conflicts": single_errors,
            })
            summary = groups.setdefault(f"{name}/{arm}", {
                "minimum_cut_histogram": Counter(), "single_error_possible": 0, "rows": 0,
            })
            summary["minimum_cut_histogram"][len(cuts)] += 1
            summary["single_error_possible"] += bool(single_errors)
            summary["rows"] += 1
        output[menu] = certificates
        aggregations[menu] = groups
    return output, aggregations, required_doubles


def main():
    start, started = perf_counter(), utc()
    tiny = validate_tiny()
    corpus = panels_from_directions()
    adjacent = {body: sum(a == b for a, b in zip(glyphs, glyphs[1:])) for body, glyphs in corpus.items()}
    snapshot = json.loads(OUT.read_text(encoding="utf-8"))
    assert {body: len(glyphs) for body, glyphs in corpus.items()} == snapshot["body_lengths"]
    rows, totals, doubles = analyze_receipt(corpus, snapshot)
    result = {
        "started_utc": started, "finished_utc": utc(),
        "elapsed_seconds_before_write": perf_counter() - start,
        "exhaustive_binary_cases": tiny,
        "canonical_body_adjacent_equalities": adjacent, "source_adjacent_equalities": doubles,
        "totals_by_form": totals, "certificates": rows,
    }
    output = OUT.with_name("obstructions.json")
    output.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{result['finished_utc']} checked {sum(map(len, rows.values()))} fixed placements "
          f"and {sum(tiny.values())} exhaustive binary cases in {result['elapsed_seconds_before_write']:.3f}s")


if __name__ == "__main__":
    main()
