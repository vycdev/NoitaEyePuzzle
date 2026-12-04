"""Rebuild Eye positions and audit W209 forecast ratios as exact products."""

import argparse
import csv
import json
import math
import re
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path


OUT = Path("results/work/W209")
RAW = Path("generated/work_W209")
BODY_NAMES = [f"{side}{n}" for n in range(1, 5) for side in ("E", "W")] + ["E5"]
PHYSICAL_NAMES = [("east" if p[0] == "E" else "west") + p[1] for p in BODY_NAMES]
EPS = 1e-12


def load_json(path):
    return json.loads(path.read_text())


def physical_words():
    messages = load_json(Path("data/derived/messages.json"))["messages"]
    values = {}
    cells = 0
    for name in PHYSICAL_NAMES:
        rows = messages[name]["rows"]
        consumed = []
        numbers = []
        for r in range(0, len(rows), 2):
            upper, lower = rows[r:r + 2]
            for block in range(0, max(len(upper), len(lower)), 3):
                up = [(r, block), (r, block + 1), (r + 1, block)]
                down = [(r + 1, block + 2), (r + 1, block + 1), (r, block + 2)]
                for coords in (up, down):
                    existing = [(y, x) for y, x in coords if x < len(rows[y])]
                    if existing:
                        assert len(existing) == 3
                        digits = "".join(str(rows[y][x]) for y, x in existing)
                        numbers.append(int(digits, 5))
                        consumed.extend(existing)
        expected = [(y, x) for y, line in enumerate(rows) for x in range(len(line))]
        assert sorted(consumed) == expected
        assert numbers == messages[name]["values"]
        cells += len(consumed)
        values[name] = numbers
    seen = defaultdict(int)
    with Path("data/derived/trigrams.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            name, i = row["message"], int(row["index"])
            assert i == seen[name]
            assert int(row["digits_base5"], 5) == int(row["value"]) == values[name][i]
            seen[name] += 1
    assert dict(seen) == {name: len(row) for name, row in values.items()}
    return [values[name][1:] for name in PHYSICAL_NAMES], cells


def physical_geometry(words):
    doc = Path("notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md").read_text()
    endpoints = {}
    walls = [set(range(24)) for _ in words]
    for line in doc.splitlines():
        if match := re.match(r"\| (P\d\d) \| ([EW].*?) \|", line):
            entry, text = match.groups()
            spans = re.findall(r"([EW][1-5]) \[(\d+),(\d+)\)", text)
            assert len(spans) == 2 and entry not in endpoints
            endpoints[entry] = spans
            for panel, start, stop in spans:
                body = BODY_NAMES.index(panel)
                assert 0 <= int(start) < int(stop) <= len(words[body])
                walls[body].update(range(int(start), int(stop)))
    assert list(endpoints) == [f"P{i:02d}" for i in range(1, 19)]
    return walls


def base5(label):
    low, rest = label % 5, label // 5
    return rest // 5, rest % 5, low


def observations(words, walls):
    output = []
    for body, word in enumerate(words):
        open_sites = set(range(len(word))) - walls[body]
        for pred, center, next_pos in zip(range(len(word)), range(1, len(word)), range(2, len(word))):
            if {pred, center, next_pos} <= open_sites:
                output.append((body, center, word[pred], word[center], word[next_pos]))
    return output


def group_rows(rows):
    groups = defaultdict(list)
    for index, (_, _, _, glyph, _) in enumerate(rows):
        groups[glyph].append(index)
    return groups


def catalog(rows, groups):
    menu = {}
    for glyph in sorted(groups):
        for d in range(3):
            items = [(i, rows[i][0], int(base5(rows[i][2])[d] >= 2)) for i in groups[glyph]]
            frequency = Counter(arm for _, body, arm in items if body < 6)
            if frequency[0] >= 3 and frequency[1] >= 3:
                menu[glyph, d] = items
    return menu


def ratio(counts, fixed, fixed_sizes):
    # Multiply the exact predictive probability ratios as rational numbers.
    numerator = denominator = 1
    size = sum(fixed_sizes)
    for (arm, outcome), count in counts.items():
        numerator *= ((1 + fixed[arm, outcome]) * (5 + size)) ** count
        denominator *= ((5 + fixed_sizes[arm]) * (1 + fixed[0, outcome] + fixed[1, outcome])) ** count
    return Fraction(numerator, denominator)


def log_ratio(value):
    return math.log(value.numerator) - math.log(value.denominator)


def replay_score(menu, successors, detail=False):
    estimates = {}
    for pair, items in menu.items():
        by_panel = [Counter() for _ in BODY_NAMES]
        fixed = Counter()
        totals = [0, 0]
        for index, body, arm in items:
            cell = (arm, base5(successors[index])[0])
            by_panel[body][cell] += 1
            if body < 6:
                fixed[cell] += 1
                totals[arm] += 1
        folds = []
        for held in by_panel[:6]:
            retained = fixed - held
            fold_sizes = [totals[arm] - sum(held[arm, k] for k in range(5)) for arm in (0, 1)]
            folds.append(ratio(held, retained, fold_sizes))
        estimates[pair] = (math.prod(folds), folds, by_panel, fixed, totals)
    if not estimates:
        return None, None, False, {}
    exact_maximum = max(result[0] for result in estimates.values())
    tied = [pair for pair, result in estimates.items() if log_ratio(exact_maximum / result[0]) <= EPS]
    choice = tied[0]
    training, folds, by_panel, fixed, totals = estimates[choice]
    held = [ratio(count, fixed, totals) for count in by_panel[6:]]
    both_arms = [set(key[0] for key in counts) == {0, 1} for counts in by_panel[6:]]
    replication = sum(both and log_ratio(value) > EPS for both, value in zip(both_arms, held)) >= 2
    if not detail:
        return list(choice), math.prod(held), replication, {}
    details = {
        "holds": held, "training": training, "folds": folds, "both_arms": both_arms,
        "by_body": [[[counts[arm, digit] for digit in range(5)] for arm in range(2)] for counts in by_panel],
        "training_counts": [[fixed[arm, digit] for digit in range(5)] for arm in range(2)],
        "menu": [[*pair, log_ratio(result[0])] for pair, result in estimates.items()],
        "tied": [list(pair) for pair in tied],
    }
    return list(choice), math.prod(held), replication, details


def verify_observed(expected, observed, menu, rows):
    choice, total, replication, details = observed
    assert (choice, replication) == (expected["choice"], expected["replication"])
    if choice is None:
        assert expected["total"] is None and not menu
        return
    for field in ("by_body", "training_counts", "both_arms", "tied"):
        assert expected[field] == details[field]
    for field, ratios in (("fold_gains", details["folds"]), ("held_gains", details["holds"])):
        assert all(abs(nats - log_ratio(ratio_)) < EPS for nats, ratio_ in zip(expected[field], ratios))
    for (g0, d0, v0), (g1, d1, v1) in zip(expected["menu"], details["menu"]):
        assert (g0, d0) == (g1, d1) and abs(v0 - v1) < EPS
    assert len(menu) == len(expected["menu"]) == len(details["menu"])
    assert abs(log_ratio(total) - expected["total"]) < EPS
    assert abs(log_ratio(details["training"]) - expected["training_gain"]) < EPS
    locations = [[body, rows[index][1], arm] for index, body, arm in menu[tuple(choice)]]
    assert expected["locations"] == locations


def possible_choices(words, walls, rows, menu):
    by_coverage = Counter()
    out = []
    index = [defaultdict(list) for _ in words]
    for panel, word in enumerate(words):
        for pos, glyph in enumerate(word):
            index[panel][glyph].append(pos)
    for (glyph, dim), items in menu.items():
        counts = Counter((b, arm) for _, b, arm in items)
        independent = Counter()
        for body, word in enumerate(words):
            for pos in index[body][glyph]:
                if 0 < pos < len(word) - 1 and all(j not in walls[body] for j in (pos - 1, pos, pos + 1)):
                    independent[body, int(base5(word[pos - 1])[dim] > 1)] += 1
        assert counts == independent
        held = [[counts[(body, arm)] for arm in (0, 1)] for body in range(6, 9)]
        both = sum(all(pair) for pair in held)
        by_coverage[both] += 1
        out.append({"center": glyph, "coordinate": dim, "held_arms": held, "both_arm_panels": both})
    return {
        "choices_by_both_arm_panels": [by_coverage[k] for k in range(4)],
        "choices": out,
        "rows_per_panel": [sum(row[0] == i for row in rows) for i in range(9)],
    }


def audit_case(stage, case, expected, walls, eye_words=None):
    stem = f"stage{stage}_case{case:02d}"
    saved = load_json(RAW / f"{stem}.json")
    words = saved["words"]
    assert all(len(word) > len(holes) for word, holes in zip(words, walls))
    if eye_words is not None:
        assert words == eye_words
    rows = observations(words, walls)
    groups = group_rows(rows)
    menu = catalog(rows, groups)
    observed = replay_score(menu, [row[4] for row in rows], detail=True)
    verify_observed(expected, observed, menu, rows)
    margins = {glyph: Counter(rows[index][4] for index in group) for glyph, group in groups.items()}
    arrays = (RAW / f"{stem}.bin").read_bytes()
    fixed_cells = {(b, site + delta) for b, site, _, _, _ in rows for delta in (-1, 0)}
    glued = []
    for index, (body, site, _, _, value) in enumerate(rows):
        if (body, site + 1) in fixed_cells:
            glued.append((index, value))
    exact_hits = 0
    max_error = 0
    compatible = 0
    legal_words = 0
    references = saved["references"]
    assert len(references) == 399 and len(arrays) == len(rows) * 399
    for rep, reference in enumerate(references):
        shuffled = arrays[rep * len(rows):(rep + 1) * len(rows)]
        for glyph, group in groups.items():
            assert Counter(shuffled[index] for index in group) == margins[glyph]
        if all(shuffled[index] == original for index, original in glued):
            compatible += 1
            if eye_words is not None:
                rebuilt = [word.copy() for word in words]
                for (body, site, _, _, _), proposed in zip(rows, shuffled):
                    rebuilt[body][site + 1] = proposed
                if all(all(a != b for a, b in zip(word, word[1:])) for word in rebuilt):
                    legal_words += 1
        choice, total, replication, _ = replay_score(menu, shuffled)
        assert choice == reference[0] and replication == reference[2]
        if total is not None:
            error = abs(log_ratio(total) - reference[1])
            max_error = max(max_error, error)
            assert error < EPS
            # The exact order test also verifies no distinct ratio at the
            # observed rank was absorbed by the configured float tolerance.
            exact_hits += total >= observed[1]
        else:
            assert reference[1] is None
    if observed[1] is not None:
        assert exact_hits == expected["null_hits"]
        assert (1 + exact_hits) / 400 == expected["p"]
    else:
        assert expected["p"] is None
    return {
        "references": len(references), "max_log_error": max_error,
        "successor_margins_verified": len(groups) * len(references),
        "physically_gluable": compatible, "word_reconstructed_no_doubles": legal_words,
        "successors_overlapping_fixed_sites": len(glued),
        "geometry": possible_choices(words, walls, rows, menu) if eye_words is not None else None,
    }


def verify_plant(case, walls):
    num = case["case"]
    main = load_json(RAW / f"stage11_case{num:02d}.json")["words"]
    switched = load_json(RAW / f"stage12_case{num:02d}.json")["words"]
    glyph, dim = case["truth"]["target"]
    digits = case["truth"]["digits"]
    assert main[:6] == switched[:6]
    for packet, use_permutation in ((main, False), (switched, True)):
        for body, (word, truth) in enumerate(zip(packet, case["truth"]["bodies"])):
            eligible = {center for center, value in enumerate(word) if value == glyph}
            assert eligible == set(truth["sites"]) and len(eligible) == 4
            assert len(set(truth["predecessors"])) == 4
            perm = truth["permutation"] if use_permutation else list(range(4))
            assert sorted(perm) == list(range(4))
            for i, site in enumerate(truth["sites"]):
                assert all(pos not in walls[body] for pos in (site - 1, site, site + 1))
                assert word[site - 1] == truth["predecessors"][i]
                assert int(base5(word[site - 1])[dim] >= 2) == truth["roles"][i]
                assert base5(word[site + 1])[0] == digits[truth["roles"][perm[i]]]
            assert all(a != b for a, b in zip(word, word[1:]))
    return 2 * 9 * 4


def verify_hidden(case):
    number = case["case"]
    packet = load_json(RAW / f"stage30_case{number:02d}.json")["words"]
    hidden = load_json(RAW / f"stationary_hidden{number:02d}.json")
    glyph, dim = case["truth"]["target"]
    digits = case["truth"]["digits"]
    for word, source in zip(packet, hidden):
        assert word == [x if x < 83 else glyph for x in source]
        for a, b, c in zip(source, source[1:], source[2:]):
            if b in (83, 84):
                assert b - 83 == int(base5(a)[dim] >= 2)
                assert c < 83 and c != glyph and base5(c)[0] == digits[b - 83]
    return sum(map(len, packet))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("eyes", "controls", "stationary"))
    args = parser.parse_args()
    started = time.monotonic()
    reference = load_json(OUT / f"{args.stage}.json")
    if args.stage == "eyes":
        eye_words, physical_cells = physical_words()
        walls = physical_geometry(eye_words)
        receipt = audit_case(20, 0, reference["observed"], walls, eye_words)
        assert receipt["geometry"]["rows_per_panel"] == reference["centers_per_body"]
        assert list(map(len, walls)) == reference["blocked_per_body"]
        results = {"physical_cells": physical_cells, "trigrams": sum(map(len, eye_words)) + 9, **receipt}
    else:
        cases = reference["cases"]
        first_stage = 11 if args.stage == "controls" else 30
        synthetic = load_json(RAW / f"stage{first_stage}_case00.json")["words"]
        walls = physical_geometry(synthetic)
        receipts = []
        checked = 0
        for case in cases:
            if args.stage == "controls":
                checked += verify_plant(case, walls)
                for stage, name in ((11, "merged"), (12, "switched")):
                    receipts.append(audit_case(stage, case["case"], case[name], walls))
            else:
                checked += verify_hidden(case)
                receipts.append(audit_case(30, case["case"], case["score"], walls))
        results = {
            "checked_plant_triplets_or_stationary_cells": checked,
            "packets": len(receipts),
            "references": sum(result["references"] for result in receipts),
            "successor_margins_verified": sum(result["successor_margins_verified"] for result in receipts),
            "max_log_error": max(result["max_log_error"] for result in receipts),
        }
    results["seconds"] = time.monotonic() - started
    (OUT / f"replay_{args.stage}.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    if args.stage == "eyes":
        print(results["geometry"]["choices_by_both_arm_panels"], results["physically_gluable"])
    else:
        print(results)


if __name__ == "__main__":
    main()
