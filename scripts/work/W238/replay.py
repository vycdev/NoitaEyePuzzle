"""Rebuild physical Eye triangles and replay W238 by expanding marker runs."""

import json
from itertools import cycle, groupby, islice


def physical_cells(path, names):
    messages = json.loads(path.read_text(encoding="utf-8"))["messages"]
    panels = []
    for name in names:
        message = messages[name]
        grid = {}
        for eye in message["glyphs"]:
            row, col = eye["row"], eye["col"]
            assert eye["x2"] == 2 * col + row % 2
            assert (row, col) not in grid and 0 <= eye["orientation"] < 5
            grid[row, col] = eye["orientation"]
        assert grid == {
            (row, col): pupil
            for row, pupils in enumerate(message["rows"])
            for col, pupil in enumerate(pupils)
        }

        anchors = []
        for row, col in grid:
            if row % 2 == 0 and col % 3 == 0:
                anchors.append(((row, col, 0), ((row, col), (row, col + 1), (row + 1, col))))
            elif row % 2 == 1 and col % 3 == 2:
                anchors.append(((row - 1, col - 2, 1),
                                ((row, col), (row, col - 1), (row - 1, col))))

        used, records = set(), []
        for (row, _, down), eyes in sorted(anchors):
            assert all(eye in grid and eye not in used for eye in eyes)
            used.update(eyes)
            digits = "".join(str(grid[eye]) for eye in eyes)
            records.append({
                "row_pair": row // 2, "type": "down" if down else "up",
                "digits_base5": digits, "value": int(digits, 5),
                "coordinates": [list(eye) for eye in eyes],
            })
        assert used == set(grid)
        assert [record["value"] for record in records] == message["values"]
        assert len(records) == len(message["trigrams"])
        for index, (record, stored) in enumerate(zip(records, message["trigrams"])):
            assert stored["index"] == index
            for field in ("row_pair", "type", "coordinates", "value"):
                assert record[field] == stored[field]
        panels.append(records)
    return panels


def expand(wire, alphabet, head, reserved):
    marker_set = set(reserved)
    literal = dict(zip(
        (rank for rank in range(len(alphabet)) if rank not in marker_set),
        dict.fromkeys(head + alphabet),
    ))
    parts = []
    last = None
    for markers, block in groupby(wire, key=marker_set.__contains__):
        ranks = list(block)
        if markers:
            if last is None:
                return "".join(parts), "initial_marker"
            for received, expected in zip(ranks, cycle(reserved)):
                if received != expected:
                    return "".join(parts), "marker_phase"
                parts.append(last)
        else:
            letters = [literal[rank] for rank in ranks]
            for previous, letter in zip([last, *letters], letters):
                if letter == previous:
                    return "".join(parts), "ordinary_repeat"
                parts.append(letter)
            last = letters[-1]
    return "".join(parts), None


def encode(text, alphabet, head, reserved):
    ranks = iter(rank for rank in range(len(alphabet)) if rank not in reserved)
    literal = {}
    for letter in head + alphabet:
        if letter not in literal:
            rank = next(ranks, None)
            if rank is None:
                break
            literal[letter] = rank
    wire = []
    for letter, run in groupby(text):
        wire.append(literal[letter])
        next(run)
        repeat_count = sum(1 for _ in run)
        wire.extend(islice(cycle(reserved), repeat_count))
    return wire
