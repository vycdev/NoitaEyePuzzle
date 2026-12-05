"""Reproject the CSV onto the physical grid and replay W330 via equality comparisons."""

import csv
import itertools
import json
import random
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

from row_match import (
    ATLAS, CSV, DRAWS, JSON, NOMINATED, NAMES, PAIRS, PANELS, RESULT, file_info, now, save,
)


def reconstruct():
    packet = json.loads(JSON.read_text())["messages"]
    grid = {p: {} for p in PANELS}
    canonical = {p: [] for p in PANELS}
    geometry = {p: defaultdict(int) for p in PANELS}
    by_name = dict(zip(NAMES, PANELS))
    with CSV.open(newline="") as stream:
        for record in csv.DictReader(stream):
            name = record["message"]
            panel = by_name[name]
            raw_index = int(record["index"])
            row_pair = int(record["row_pair"])
            row, within = 2 * row_pair, geometry[panel][row_pair]
            col = 3 * (within // 2)
            center_x2 = 2 * col + (1 if within % 2 == 0 else 4)
            if within % 2 == 0:
                x2_coords = [(row, center_x2 - 1), (row, center_x2 + 1), (row + 1, center_x2)]
                direction = "up"
            else:
                x2_coords = [(row + 1, center_x2 + 1), (row + 1, center_x2 - 1), (row, center_x2)]
                direction = "down"
            coords = [[r, (x2 - r % 2) // 2] for r, x2 in x2_coords]
            glyph = packet[name]["trigrams"][raw_index]
            digits = record["digits_base5"]
            value = int(digits, 5)
            assert raw_index == len(canonical[panel]) == glyph["index"]
            assert value == int(record["value"]) == glyph["value"] == packet[name]["values"][raw_index]
            assert direction == record["type"] == glyph["type"]
            assert glyph["coordinates"] == coords and glyph["row_pair"] == row_pair
            assert glyph["digits"] == list(map(int, digits))
            for slot, ((r, c), digit) in enumerate(zip(coords, digits)):
                assert (r, c) not in grid[panel]
                grid[panel][r, c] = (digit, raw_index, slot, x2_coords[slot][1])
            canonical[panel].append(value)
            geometry[panel][row_pair] += 1
    rows, owners = {}, {}
    for panel, name in zip(PANELS, NAMES):
        message = packet[name]
        cells = grid[panel]
        assert len(cells) == len(message["glyphs"]) == sum(map(len, message["rows"]))
        for glyph in message["glyphs"]:
            r, c = glyph["row"], glyph["col"]
            digit, _, _, x2 = cells[r, c]
            assert int(digit) == glyph["orientation"] == message["rows"][r][c]
            assert x2 == glyph["x2"]
        for r, raw_row in enumerate(message["rendered_stream"].split("5")[:-1]):
            assert raw_row == "".join(cells[r, c][0] for c in range(len(message["rows"][r])))
        rows[panel] = "".join(cells[1, c][0] for c in range(len(message["rows"][1])))
        owners[panel] = [cells[1, c][1:3] for c in range(len(rows[panel]))]
    tallies = {panel: len(cells) for panel, cells in grid.items()}
    for panel, digits in zip(NOMINATED, (411, 342)):
        assert [p for p in PANELS if tallies[p] == digits] == [panel]
    return rows, canonical, owners, tallies


def replay_geometry(canonical, owners):
    depths = {}
    for pair in PAIRS:
        a, b = [canonical[p][1:] for p in pair]
        depths[pair] = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    deepest = {p: max(d for pair, d in depths.items() if p in pair) for p in PANELS}
    masks = {p: {col for col, (raw, _) in enumerate(owners[p]) if raw <= deepest[p]} for p in PANELS}
    cols_by_owner = {p: {owner: col for col, owner in enumerate(owners[p])} for p in PANELS}
    registered = {pair: defaultdict(list) for pair in PAIRS}
    atlas_sides = defaultdict(list)
    for line in ATLAS.read_text().splitlines():
        if not re.match(r"^\| P\d\d \| \w+ \[", line):
            continue
        passage, ranges, *_ = [col.strip() for col in line.strip("|").split("|")]
        left, ls, le, right, rs, re_ = re.findall(r"[EW]\d|\d+", ranges)
        for bi, bj in zip(range(int(ls), int(le)), range(int(rs), int(re_))):
            atlas_sides[left, bi].append(passage)
            atlas_sides[right, bj].append(passage)
            for slot in range(3):
                i = cols_by_owner[left].get((bi + 1, slot))
                j = cols_by_owner[right].get((bj + 1, slot))
                if i is not None and j is not None:
                    registered[left, right][i, j].append(passage)
    return depths, masks, registered, atlas_sides


def diagonals(rows, masks, registered):
    prepared = {}
    for pair in PAIRS:
        a, b = pair
        height, width = len(rows[a]), len(rows[b])
        lines = []
        for offset in range(1 - height, width):
            i, j = max(0, -offset), max(0, offset)
            length = min(height - i, width - j)
            running = [0]
            for k in range(length):
                usable = i + k not in masks[a] and j + k not in masks[b]
                usable = usable and not registered[pair].get((i + k, j + k))
                running.append(running[-1] + usable)
            lines.append((i, j, length, running))
        prepared[pair] = lines
    return prepared


def equality_lengths(a, b):
    """For each start, stop at the first new disagreement of pairwise equality."""
    limit = min(len(a), len(b))
    spans = [limit - start for start in range(limit)]
    frontier = 0
    for end in range(1, limit):
        for previous in range(end - 1, frontier - 1, -1):
            if (a[previous] == a[end]) != (b[previous] == b[end]):
                for start in range(frontier, previous + 1):
                    spans[start] = end - start
                frontier = previous + 1
                break
    return spans


def score(packet, prepared, retain=False):
    overall = 0
    nominated = None
    menu = {}
    for pair, lines in prepared.items():
        a, b = [packet[p] for p in pair]
        entries = [None] * (len(a) * len(b)) if retain else None
        for i, j, length, running in lines:
            left, right = a[i:i + length], b[j:j + length]
            spans = equality_lengths(left, right)
            for start, span in enumerate(spans):
                residual = running[start + span] - running[start]
                overall = max(overall, residual)
                if retain or (pair == NOMINATED and i == j == start == 0):
                    literal = next((end - start for end in range(start, start + span)
                                    if left[end] != right[end]), span)
                    triple = [literal, span, residual]
                    if retain:
                        entries[(i + start) * len(b) + j + start] = triple
                    if pair == NOMINATED and i == j == start == 0:
                        nominated = triple
        if retain:
            menu[pair] = entries
    return overall, nominated, menu


def permute(rows, masks, draw):
    packet = {}
    for p, row in rows.items():
        cells = list(row)
        free = [i for i in range(len(row)) if i not in masks[p]]
        rng = random.Random(f"W330:digits:{draw}:{p}")
        for k in range(len(free) - 1, 0, -1):
            a, b = free[k], free[rng.randrange(k + 1)]
            cells[a], cells[b] = cells[b], cells[a]
        packet[p] = "".join(cells)
    return packet


def main():
    start, wall, cpu = now(), time.monotonic(), time.process_time()
    primary = json.loads((RESULT / "primary.json").read_text())
    for _, _, a, b, span in primary["control_records"]:
        assert equality_lengths(a, b)[0] == span
    rows, canonical, owners, tallies = reconstruct()
    depths, masks, registered, sides = replay_geometry(canonical, owners)
    assert tallies == primary["digit_counts"] and rows == primary["row_1"]
    assert {"/".join(pair): d for pair, d in depths.items()} == primary["opening_depths"]
    assert {p: sorted(cols) for p, cols in masks.items()} == primary["frozen_columns"]
    for cell in primary["nominated"]["cells"]:
        i, j = cell["columns"]
        a, b = NOMINATED
        ri, si = owners[a][i]
        rj, sj = owners[b][j]
        assert cell == dict(columns=[i, j], digits=[rows[a][i], rows[b][j]],
                            raw_glyphs=[ri, rj], slots=[si, sj],
                            opening=ri == rj and 1 <= ri <= depths[a, b] and si == sj,
                            frame=[ri == 0, rj == 0], frozen=[i in masks[a], j in masks[b]],
                            atlas=registered[a, b].get((i, j), []),
                            atlas_sides=[sides[a, ri - 1], sides[b, rj - 1]])
    prepared = diagonals(rows, masks, registered)
    maximum, nominated, menu = score(rows, prepared, retain=True)
    alphabet = primary["encoding"]
    for pair, entries in menu.items():
        expected = primary["menu"]["/".join(pair)]
        reconstructed = list(zip(*(map(alphabet.index, expected[key])
                                   for key in ("literal", "bijective", "residual"))))
        assert [tuple(entry) for entry in entries] == reconstructed
        assert entries[0] == expected["at_zero"]
    assert maximum == primary["maximum_residual"] and nominated == primary["nominated"]["lengths"]
    a, b = [rows[p] for p in NOMINATED]
    conflict = next(((end, i) for end in range(min(len(a), len(b))) for i in range(end)
                     if (a[i] == a[end]) != (b[i] == b[end])), None)
    if conflict:
        assert conflict[0] == nominated[1]
        assert conflict[1] == primary["nominated"]["first_conflict_earlier_columns"][0]
    else:
        assert nominated[1] == min(len(a), len(b))
    assert primary["nominated"]["equal_15"] == (a[:15] == b[:15])
    assert primary["nominated"]["map_39"] == (conflict is None)
    histogram = Counter()
    for draw in range(DRAWS):
        null_maximum, origin, _ = score(permute(rows, masks, draw), prepared)
        assert [null_maximum, *origin] == primary["null_draws"][draw]
        histogram[null_maximum] += 1
    tail = [1 + sum(count for n, count in histogram.items() if n >= maximum), DRAWS + 1]
    assert tail == primary["adjusted_tail"]
    receipt = dict(
        passed=True, start_utc=start, end_utc=now(), wall_seconds=time.monotonic() - wall,
        cpu_seconds=time.process_time() - cpu, reconstructed_cells=sum(tallies.values()),
        checked_trigrams=sum(map(len, canonical.values())),
        controls=len(primary["control_records"]),
        observed_origins=sum(map(len, menu.values())), null_packets=DRAWS,
        null_origins=DRAWS * sum(map(len, menu.values())), null_histogram=histogram,
        first_disagreement=conflict, tail=tail,
        inputs=[file_info(path) for path in (RESULT / "primary.json", CSV, JSON, ATLAS)],
        script=file_info(Path(__file__).resolve()))
    save("replay.json", receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
