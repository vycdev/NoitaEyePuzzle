"""Recount source/atlas geometry through character cuts and equality kernels."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
EYE_CSV = ROOT / "data/derived/trigrams.csv"
EYE_JSON = ROOT / "data/derived/messages.json"
OUT = ROOT / "results/work/W070"
ALPHABET = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖ")
ANCHOR = "SANANVIRKKOINOINNIMESI"
NAMES = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()


def read_verse(path):
    chapters = []
    for row, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        label = raw.strip()
        if label.startswith("*** END OF THE PROJECT GUTENBERG EBOOK"):
            break
        head, sep, word = label.partition(" ")
        if sep and head.isalpha() and word.casefold() == "runo":
            chapters.append([])
        elif label and chapters:
            if not raw.startswith("  "):
                raise ValueError(f"unrecognized verse indentation at {row}")
            letters = "".join(ch for ch in unicodedata.normalize("NFC", label).upper() if ch in ALPHABET)
            if letters:
                chapters[-1].append((row, letters))
    if len(chapters) != 50 or not all(chapters):
        raise ValueError("the edition must have 50 nonempty runos")
    return chapters


def centered(chapter, anchor, radius):
    lo = max(anchor - radius, 0)
    hi = min(anchor + radius + 1, len(chapter))
    rows, lines = zip(*chapter[lo:hi])
    return lines, anchor - lo, rows


def char_catalog(lines, anchor, widths=(25, 34)):
    text = "".join(lines)
    cuts = [0]
    for line in lines:
        cuts.append(cuts[-1] + len(line))
    index = {cut: line_no for line_no, cut in enumerate(cuts)}
    groups = defaultdict(list)
    for left in cuts:
        for size in range(widths[0], widths[1] + 1):
            right = left + size
            if right not in index:
                continue
            start_line, stop_line = index[left], index[right]
            inner_cuts = tuple(cut - left for cut in cuts[start_line + 1:stop_line])
            groups[text[left:right], inner_cuts].append((start_line, stop_line))
    return groups, tuple(cut - cuts[anchor] for cut in cuts)


def independent_compare(first, second, widths=(25, 34)):
    a, cuts_a = char_catalog(*first, widths)
    b, cuts_b = char_catalog(*second, widths)
    matches = sorted((x, y) for key in a for x in a[key] for y in b.get(key, ()))
    ordered = []
    witnesses = []
    for early, late in product(matches, repeat=2):
        a_from, a_to = early[0][1], late[0][0]
        b_from, b_to = early[1][1], late[1][0]
        if a_from > a_to or b_from > b_to:
            continue
        change = (cuts_b[b_to] - cuts_b[b_from]) - (cuts_a[a_to] - cuts_a[a_from])
        ordered.append({"early": early, "late": late, "change": change})
        if not change:
            continue
        side = int(change > 0)
        lower, upper = (b_from, b_to) if side else (a_from, a_to)
        cut = cuts_b if side else cuts_a
        blocks = [
            (start, end)
            for start, end in combinations(range(lower, upper + 1), 2)
            if end - start <= 2 and cut[end] - cut[start] == abs(change)
        ]
        if blocks:
            offset_early = cuts_b[early[1][0]] - cuts_a[early[0][0]]
            witnesses.append({
                "early": early, "late": late, "offsets": [offset_early, offset_early + change],
                "change": change, "longer_side": side, "length_blocks": blocks,
            })
    return {
        "eligible": [sum(map(len, groups.values())) for groups in (a, b)],
        "islands": matches,
        "ordered": ordered,
        "witnesses": witnesses,
        "changes": sorted({row["change"] for row in witnesses}),
    }


def read_atlas(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        fields = [cell.strip() for cell in line.strip("|").split("|")]
        if len(fields) != 9 or not fields[0].startswith("P") or not fields[0][1:].isdigit():
            continue
        a, b = fields[1].split(" / ")
        name_a, interval_a = a.split(" ")
        name_b, interval_b = b.split(" ")
        lo_a, hi_a = map(int, interval_a[1:-1].split(","))
        lo_b, hi_b = map(int, interval_b[1:-1].split(","))
        if int(fields[2]) != lo_b - lo_a or not (25 <= hi_a - lo_a == hi_b - lo_b == int(fields[3]) <= 34):
            raise ValueError(f"atlas interval measurements disagree at {fields[0]}")
        endpoints = sorted(
            [(name_a, lo_a, hi_a), (name_b, lo_b, hi_b)], key=lambda row: NAMES.index(row[0])
        )
        rows.append((fields[0], *endpoints))
    if len(rows) != 18:
        raise ValueError(f"expected 18 rows, received {len(rows)}")
    return rows


def eyes():
    messages = json.loads(EYE_JSON.read_text(encoding="utf-8"))["messages"]
    csv_values = defaultdict(list)
    with EYE_CSV.open(encoding="utf-8", newline="") as file:
        for record in csv.DictReader(file):
            name = record["message"]
            value = int(record["value"])
            if int(record["index"]) != len(csv_values[name]) or int(record["digits_base5"], 5) != value:
                raise ValueError(f"invalid ordered base-5 CSV row in {name}")
            csv_values[name].append(value)
    if {name: message["values"] for name, message in messages.items()} != csv_values:
        raise ValueError("Eye JSON and CSV labels differ")
    return {name[0].upper() + name[-1]: values[1:] for name, values in csv_values.items()}


def same_kernel(a, b):
    return len(a) == len(b) and all(
        (a[i] == a[j]) == (b[i] == b[j]) for i, j in combinations(range(len(a)), 2)
    )


def physical_rows(rows, bodies):
    checked = 0
    for name, (body_a, lo_a, hi_a), (body_b, lo_b, hi_b) in rows:
        a, b = bodies[body_a], bodies[body_b]
        if not (hi_a <= len(a) and hi_b <= len(b) and same_kernel(a[lo_a:hi_a], b[lo_b:hi_b])):
            raise ValueError(f"atlas core does not replay at {name}")
        # Bounds and immediate neighboring equality-kernel obstruction.
        if lo_a and lo_b and same_kernel(a[lo_a - 1:hi_a], b[lo_b - 1:hi_b]):
            raise ValueError(f"atlas core extends to the left at {name}")
        if hi_a < len(a) and hi_b < len(b) and same_kernel(a[lo_a:hi_a + 1], b[lo_b:hi_b + 1]):
            raise ValueError(f"atlas core extends to the right at {name}")
        checked += hi_a - lo_a
    return checked


def transition_geometry(rows):
    transitions = []
    adjacent = {}
    for (name_a, a0, a1), (name_b, b0, b1) in product(rows, repeat=2):
        if (a0[0], a1[0]) != (b0[0], b1[0]):
            continue
        gaps = [b0[1] - a0[2], b1[1] - a1[2]]
        if min(gaps) < 0:
            continue
        change = gaps[1] - gaps[0]
        transitions.append({
            "bodies": [a0[0], a1[0]], "early": name_a, "late": name_b,
            "offsets": [a1[1] - a0[1], b1[1] - b0[1]], "change": change,
        })
        adjacent[name_a, name_b] = gaps, a0[2] - a0[1], b0[2] - b0[1]
    return transitions, adjacent


def canonical(obj):
    return json.loads(json.dumps(obj, ensure_ascii=False))


def shuffled(lines, anchor, rng):
    flanks = (list(lines[:anchor]), list(lines[anchor + 1:]))
    for flank in flanks:
        rng.shuffle(flank)
    return tuple(flanks[0] + [lines[anchor]] + flanks[1]), anchor


def replay_nulls(windows, transitions, seed):
    rng = random.Random(seed)
    atlas_scores, replay_scores = Counter(), Counter()
    for _ in range(199):
        a, b, c = [shuffled(*window, rng) for window in windows]
        training, held = independent_compare(a, b), independent_compare(a, c)
        agreed = set(training["changes"]) & set(held["changes"])
        atlas_scores[sum(row["change"] in agreed for row in transitions)] += 1
        replay_scores[sum(row["change"] in agreed for row in held["witnesses"])] += 1
    return json.loads(json.dumps(atlas_scores)), json.loads(json.dumps(replay_scores))


def arbitrary_order_control(first, second):
    common = list((Counter(first) & Counter(second)).elements())
    lengths = sorted(len(line) for line in common)
    reachable = {
        sum(combination)
        for size in range(1, len(lengths) + 1)
        for combination in combinations(lengths, size)
    }
    return {
        "shared_lines": sorted(common), "lengths": lengths,
        "subset_widths": sorted(reachable), "possible_widths": sorted(set(range(25, 35)) & reachable),
    }


def capacity(chapters, adjacent):
    singles = Counter()
    doubles = Counter()
    for chapter in chapters:
        lengths = [len(line) for _, line in chapter]
        singles.update(lengths)
        doubles.update(a + b for a, b in zip(lengths, lengths[1:]))
    verse_blocks = singles + doubles
    cases = []
    for (early, late), (gaps, width_a, width_b) in adjacent.items():
        shift = gaps[1] - gaps[0]
        possible = []
        trims = 0
        for trim_a, trim_b in product(range(width_a - 24), range(width_b - 24)):
            trims += 1
            adjusted = [gap + trim_a + trim_b for gap in gaps]
            if all(gap in verse_blocks for gap in adjusted):
                possible.append({"facing_edge_trims": [trim_a, trim_b], "gaps": adjusted})
        cases.append({
            "early": early, "late": late, "signed_change": shift, "full_gaps": gaps,
            "one_sided_verse_blocks": verse_blocks[abs(shift)],
            "trim_settings": trims, "replacement_length_settings": possible,
        })
    return {
        "single_line_lengths": dict(sorted(singles.items())),
        "two_line_lengths": dict(sorted(doubles.items())),
        "cases": cases,
    }


def compare_synthetic_implementations():
    import verse_islands

    rng = random.Random(700003071)
    exercised = Counter()
    pool = ("A" * 11, "B" * 14, "C" * 16, "D" * 18, "E" * 25, "F" * 34)
    for index in range(400):
        first = tuple(rng.choices(pool, k=rng.randrange(4, 9)))
        position = rng.randrange(1, len(first) - 1)
        fill = tuple(rng.choices(pool, k=1 + index % 2))
        second = first[:position] + fill + first[position:]
        if index % 4 >= 2:
            first, second = second, first
        if index % 7 == 0:
            second = second[:-1] + ("X" + second[-1][1:],)
        first_anchor, second_anchor = rng.randrange(len(first)), rng.randrange(len(second))
        expected = verse_islands.compare(
            verse_islands.Window(first, first_anchor), verse_islands.Window(second, second_anchor)
        )
        actual = independent_compare((first, first_anchor), (second, second_anchor))
        if expected != actual:
            raise ValueError(f"comparison disagreement on synthetic pair {index}")
        for witness in actual["witnesses"]:
            side = "+" if witness["change"] > 0 else "-"
            for lo, hi in witness["length_blocks"]:
                exercised[f"{side}{hi - lo}"] += 1
    if set(exercised) != {"+1", "-1", "+2", "-2"}:
        raise ValueError("synthetic replay did not exercise every edit direction and block size")
    return {"pairs": 400, "witness_blocks_by_sign_and_size": dict(exercised)}


def run(utc):
    started = time.monotonic()
    synthetic = compare_synthetic_implementations()
    train = json.loads((OUT / "TRAIN_SEAL.json").read_text(encoding="utf-8"))
    observed = json.loads((OUT / "PRIMARY.json").read_text(encoding="utf-8"))
    chapters = read_verse(BOOK)
    chapter = chapters[2]
    anchors = [index for index, (_, line) in enumerate(chapter) if line == ANCHOR][:3]
    windows = [centered(chapter, anchor, 6) for anchor in anchors]
    window_records = [
        {"anchor_index": anchor, "file_rows": rows, "lines": lines} for lines, anchor, rows in windows
    ]
    if canonical(window_records) != train["windows"] + [observed["held_out_window"]]:
        raise ValueError("independent extraction did not reproduce the verse neighborhoods")
    a, b, c = [window[:2] for window in windows]
    if canonical(independent_compare(a, b)) != train["training"]:
        raise ValueError("training replay differs")
    if canonical(independent_compare(a, c)) != observed["held_out"]:
        raise ValueError("held-out replay differs")
    rows = read_atlas(ATLAS)
    bodies = eyes()
    core_cells = physical_rows(rows, bodies)
    transitions, adjacent = transition_geometry(rows)
    sort_key = lambda record: (record["early"], record["late"])
    if sorted(transitions, key=sort_key) != sorted(observed["atlas_transitions"], key=sort_key):
        raise ValueError("atlas transition replay differs")
    null_atlas, null_replays = replay_nulls([a, b, c], transitions, observed["null_seed"])
    if null_atlas != observed["null_atlas_scores"] or null_replays != observed["null_held_out_replays"]:
        raise ValueError("primary randomization replay differs")
    output = {
        "utc_from_date": utc,
        "synthetic_comparisons": synthetic,
        "replayed_nulls": 199,
        "replayed_interval_rows": len(rows),
        "replayed_core_cells": core_cells,
        "checked_eye_body_cells": sum(map(len, bodies.values())),
        "arbitrary_order_controls": [arbitrary_order_control(a[0], window[0]) for window in (b, c)],
        "edition_runo_count": len(chapters),
        "edition_total_lines": sum(map(len, chapters)),
        "literal_gap_capacity": capacity(chapters, adjacent),
        "input_sha256": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest()
                         for path in (BOOK, ATLAS, EYE_CSV, EYE_JSON)},
        "seconds_before_write": time.monotonic() - started,
    }
    with (OUT / "INDEPENDENT.json").open("x", encoding="utf-8") as file:
        json.dump(output, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print(json.dumps({key: value for key, value in output.items() if key != "literal_gap_capacity"},
                     ensure_ascii=False))
    print(json.dumps(output["literal_gap_capacity"]["cases"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    run(args.utc)
