"""Measure the W330 physical-row claims and the fixed histogram null."""

import csv
import hashlib
import itertools
import json
import random
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
JSON = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
RESULT = ROOT / "results/work/W330"
PANELS = tuple(name[0].upper() + name[-1] for name in NAMES)
PAIRS = tuple(itertools.combinations(PANELS, 2))
NOMINATED = ("E3", "E5")
REPORTED = "332041002222431"
DRAWS = 399
WIDTH = 39
ENCODING = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcd"


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def save(name, value):
    (RESULT / name).write_text(json.dumps(value, indent=2) + "\n")


def file_info(path):
    data = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(data),
                sha256=hashlib.sha256(data).hexdigest())


def parse_atlas():
    rows = []
    pattern = r"^\| (P\d+) \| (\w+) \[(\d+),(\d+)\) / (\w+) \[(\d+),(\d+)\)"
    for passage, left, start, end, right, start2, end2 in re.findall(
            pattern, ATLAS.read_text(), re.MULTILINE):
        assert int(end) - int(start) == int(end2) - int(start2)
        assert (left, right) in PAIRS
        rows.append((passage, left, int(start), int(end), right, int(start2), int(end2)))
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    return rows


def read_eye():
    data = json.loads(JSON.read_text())["messages"]
    with CSV.open(newline="") as stream:
        counts = Counter({key: count * 3 for key, count in
                          Counter(row["message"] for row in csv.DictReader(stream)).items()})
    assert tuple(data) == tuple(NAMES)
    assert {name: sum(map(len, data[name]["rows"])) for name in NAMES} == counts
    for target, panel in zip((411, 342), NOMINATED):
        assert [name for name in NAMES if counts[name] == target] == [
            NAMES[PANELS.index(panel)]
        ]
    rows, values, owners = {}, {}, {}
    for panel, name in zip(PANELS, NAMES):
        message = data[name]
        rows[panel] = "".join(map(str, message["rows"][1]))
        values[panel] = tuple(message["values"][1:])
        assert values[panel][0] == 66
        owners[panel] = {}
        for glyph in message["trigrams"]:
            for slot, (row, col) in enumerate(glyph["coordinates"]):
                if row == 1:
                    assert col not in owners[panel]
                    assert str(glyph["digits"][slot]) == rows[panel][col]
                    owners[panel][col] = (glyph["index"], slot)
        assert sorted(owners[panel]) == list(range(len(rows[panel])))
    return rows, values, owners, dict(zip(PANELS, (counts[name] for name in NAMES)))


def bijection_length(left, right, i=0, j=0):
    forward, reverse = {}, {}
    for steps, (a, b) in enumerate(zip(left[i:i + WIDTH], right[j:j + WIDTH])):
        if forward.get(a, b) != b or reverse.get(b, a) != a:
            return steps
        forward[a] = b
        reverse[b] = a
    return min(WIDTH, len(left) - i, len(right) - j)


def prefix_length(left, right):
    for index, (a, b) in enumerate(zip(left, right)):
        if a != b:
            return index
    return min(len(left), len(right))


def controls():
    checked = []
    for case in range(8):
        rng = random.Random(f"W330:plant:{case}")
        planted = REPORTED + "".join(rng.choices("01234", k=24))
        assert set(REPORTED) == set("01234")
        shifted = str.maketrans("01234", "24013")
        nonidentity = planted.translate(shifted)
        for tag, left, right, expected in (
                ("positive", planted, planted, 39),
                ("first-mutable", planted, change(planted, 15), 15),
                ("last", planted, change(planted, 38), 38),
                ("nonidentity", planted, nonidentity, 39),
                ("short", planted, planted[:-1], 38)):
            assert bijection_length(left, right) == expected
            checked.append((case, tag, left, right, expected))
    return checked


def change(row, col):
    return row[:col] + str((int(row[col]) + 1) % 5) + row[col + 1:]


def geometry(rows, values, owners, atlas):
    depths = {pair: prefix_length(*(values[p] for p in pair)) for pair in PAIRS}
    if set(depths.values()) != {2, 5, 9, 20, 24}:
        raise ValueError(f"Opening depth set differs from protocol: {set(depths.values())}")
    deepest = {p: max(d for pair, d in depths.items() if p in pair) for p in PANELS}
    frozen = {p: [owners[p][col][0] <= deepest[p] for col in range(len(rows[p]))]
              for p in PANELS}
    atlas_edges = {pair: {} for pair in PAIRS}
    atlas_sides = {p: {} for p in PANELS}
    for tag, left, start, end, right, start2, end2 in atlas:
        for i in range(start, end):
            atlas_sides[left].setdefault(i, []).append(tag)
        for j in range(start2, end2):
            atlas_sides[right].setdefault(j, []).append(tag)
        for i, j in itertools.product(owners[left], owners[right]):
            raw_left, slot_left = owners[left][i]
            raw_right, slot_right = owners[right][j]
            if start <= raw_left - 1 < end and raw_left - start == raw_right - start2:
                if slot_left == slot_right:
                    atlas_edges[left, right].setdefault((i, j), []).append(tag)
    weights = {}
    for left, right in PAIRS:
        lflags, rflags = frozen[left], frozen[right]
        weights[left, right] = [[
            int(not f and not g and (i, j) not in atlas_edges[left, right])
            for j, g in enumerate(rflags)] for i, f in enumerate(lflags)]
    return depths, deepest, frozen, atlas_edges, atlas_sides, weights


def cumulative_weights(weights):
    height, width = len(weights), len(weights[0])
    sums = [[0] * (width + 1) for _ in range(height + 1)]
    for i in range(height - 1, -1, -1):
        for j in range(width - 1, -1, -1):
            sums[i][j] = weights[i][j] + sums[i + 1][j + 1]
    return sums


def score(rows, sums, retain=False):
    best = 0
    nominated = None
    observed = {}
    for pair in PAIRS:
        left, right = (rows[p] for p in pair)
        weights = sums[pair]
        fixed = None
        origin_scores = []
        for i in range(len(left)):
            for j in range(len(right)):
                span = bijection_length(left, right, i, j)
                residual = weights[i][j] - weights[i + span][j + span]
                best = max(best, residual)
                if (i, j) == (0, 0) or retain:
                    literal = prefix_length(left[i:i + WIDTH], right[j:j + WIDTH])
                    if (i, j) == (0, 0):
                        fixed = [literal, span, residual]
                    if retain:
                        origin_scores.append([literal, span, residual])
        if retain:
            observed["/".join(pair)] = [fixed, origin_scores]
        if pair == NOMINATED:
            nominated = fixed
    return best, nominated, observed


def shuffled_rows(rows, masks, draw):
    packet = {}
    for p in PANELS:
        row = rows[p]
        mutable = [col for col, fixed in enumerate(masks[p]) if not fixed]
        digits = [row[col] for col in mutable]
        random.Random(f"W330:digits:{draw}:{p}").shuffle(digits)
        shuffled = list(row)
        for col, digit in zip(mutable, digits):
            shuffled[col] = digit
        assert Counter(shuffled) == Counter(row)
        assert all(shuffled[i] == row[i] for i, fixed in enumerate(masks[p]) if fixed)
        packet[p] = "".join(shuffled)
    return packet


def label_cells(rows, owners, depths, frozen, edges, sides, pair, i=0, j=0):
    left, right = pair
    span = min(WIDTH, len(rows[left]) - i, len(rows[right]) - j)
    cells = []
    for offset in range(span):
        a, b = i + offset, j + offset
        raw_left, slot_left = owners[left][a]
        raw_right, slot_right = owners[right][b]
        cells.append(dict(
            columns=[a, b], digits=[rows[left][a], rows[right][b]],
            raw_glyphs=[raw_left, raw_right], slots=[slot_left, slot_right],
            opening=0 < raw_left == raw_right <= depths[pair] and slot_left == slot_right,
            frame=[raw_left == 0, raw_right == 0],
            frozen=[frozen[left][a], frozen[right][b]],
            atlas=edges[pair].get((a, b), []),
            atlas_sides=[sides[left].get(raw_left - 1, []), sides[right].get(raw_right - 1, [])]))
    return cells


def main():
    start, wall, cpu = now(), time.monotonic(), time.process_time()
    calibration = controls()
    rows, values, owners, counts = read_eye()
    depths, deepest, frozen, edges, sides, weights = geometry(rows, values, owners, parse_atlas())
    sums = {pair: cumulative_weights(table) for pair, table in weights.items()}
    draws = []
    for draw in range(DRAWS):
        maximum, nominated, _ = score(shuffled_rows(rows, frozen, draw), sums)
        draws.append([maximum, *nominated])
    maximum, nominated, observed = score(rows, sums, retain=True)
    origin_counts = {}
    maxima = []
    for name, (fixed, origin_scores) in observed.items():
        left, right = name.split("/")
        width = len(rows[right])
        for index, triple in enumerate(origin_scores):
            if triple[2] == maximum:
                maxima.append(dict(pair=name, origin=list(divmod(index, width)), score=triple))
        origin_counts[name] = dict(
            at_zero=fixed,
            literal="".join(ENCODING[triple[0]] for triple in origin_scores),
            bijective="".join(ENCODING[triple[1]] for triple in origin_scores),
            residual="".join(ENCODING[triple[2]] for triple in origin_scores))
    left, right = (rows[p] for p in NOMINATED)
    replay_cells = label_cells(rows, owners, depths, frozen, edges, sides, NOMINATED)
    span = nominated[1]
    witnesses = [k for k in range(span)
                 if (left[k] == left[span]) != (right[k] == right[span])] if span < len(replay_cells) else []
    tail = lambda value: [1 + sum(draw[0] >= value for draw in draws), len(draws) + 1]
    receipt = dict(
        start_utc=start, end_utc=now(), cpu_seconds=time.process_time() - cpu,
        wall_seconds=time.monotonic() - wall,
        sources=[file_info(path) for path in (JSON, CSV, ATLAS, Path(__file__).resolve())],
        control_records=calibration, digit_counts=counts, row_1=rows,
        opening_depths={"/".join(pair): d for pair, d in depths.items()},
        deepest_shared=deepest, frozen_columns={p: [i for i, v in enumerate(row) if v]
                                                 for p, row in frozen.items()},
        menu_size=sum(len(row["literal"]) for row in origin_counts.values()),
        encoding=ENCODING, fields=["literal_length", "bijection_length", "residual_length"],
        nominated=dict(
            panels=NOMINATED, equal_15=nominated[0] >= 15 if min(len(left), len(right)) >= 15 else None,
            matches_reported=left[:15] == right[:15] == REPORTED,
            map_39=span >= 39 if min(len(left), len(right)) >= 39 else None, lengths=nominated,
            first_conflict_earlier_columns=witnesses, cells=replay_cells, adjusted_tail=tail(nominated[2])),
        maximum_residual=maximum, adjusted_tail=tail(maximum), maximizers=maxima,
        null_fields=["whole_menu_maximum", "nominated_literal", "nominated_bijective",
                     "nominated_residual"], null_draws=draws, menu=origin_counts)
    save("primary.json", receipt)
    print(json.dumps({key: receipt[key] for key in
                      ("menu_size", "maximum_residual", "adjusted_tail", "wall_seconds")}, indent=2))
    print("Nominated", nominated, "first conflict witnesses", witnesses)


if __name__ == "__main__":
    main()
