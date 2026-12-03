"""Physical-grid encoding and independent validation of derived Eye framing."""

import csv
from collections import defaultdict
import json


def read_physical(json_path, csv_path, names):
    raw = json.loads(json_path.read_text(encoding="utf-8"))["messages"]
    csv_rows = defaultdict(list)
    with csv_path.open(encoding="utf-8", newline="") as source:
        for item in csv.DictReader(source):
            records = csv_rows[item["message"]]
            assert int(item["index"]) == len(records)
            digits = item["digits_base5"]
            assert len(digits) == 3 and set(digits) <= set("01234")
            assert int(digits, 5) == int(item["value"])
            records.append((digits, int(item["row_pair"]), item["type"]))
    assert set(raw) == set(csv_rows) == set(names)

    framed = []
    for engine_id, name in enumerate(names):
        panel = raw[name]
        rows = panel["rows"]
        assert panel["engine_id"] == engine_id and len(rows) % 2 == 0
        assert panel["rendered_stream"] == "".join("".join(map(str, row)) + "5" for row in rows)
        coordinates = []
        reconstructed = []
        for pair, (upper, lower) in enumerate(zip(rows[::2], rows[1::2])):
            for start in range(0, max(len(upper), len(lower)), 3):
                for kind, sites in (
                    ("up", ((0, start), (0, start + 1), (1, start))),
                    ("down", ((1, start + 2), (1, start + 1), (0, start + 2))),
                ):
                    local_rows = (upper, lower)
                    used = [(row, col) for row, col in sites if col < len(local_rows[row])]
                    if not used:
                        continue
                    assert len(used) == 3
                    digits = "".join(str(local_rows[row][col]) for row, col in used)
                    reconstructed.append((digits, pair, kind))
                    physical_sites = [[2 * pair + row, col] for row, col in used]
                    assert panel["trigrams"][len(reconstructed) - 1]["coordinates"] == physical_sites
                    coordinates.extend(map(tuple, physical_sites))
        assert sorted(coordinates) == [(r, c) for r, row in enumerate(rows) for c in range(len(row))]
        assert reconstructed == csv_rows[name]
        values = [int(digits, 5) for digits, _, _ in reconstructed]
        assert values == panel["values"]
        framed.append(values)
    return framed


def letter_codes(chart, alphabet):
    remaining = iter(chart)
    return {
        letter: tuple(next(remaining) for _ in range(3 if "A" <= letter <= "W" else 2))
        for letter in alphabet
    }


def tag_stream(text, chart, alphabet, rule):
    pools = letter_codes(chart, alphabet)
    seen = defaultdict(int)
    emitted = []
    for position, letter in enumerate(text):
        codes = pools[letter]
        clock = seen[letter] if rule == "occurrence" else position
        emitted.append(codes[clock % len(codes)])
        seen[letter] += 1
    return emitted


def grid_encode(tape, orders):
    # Import the literal row implementation already used for W125's replay.
    from rank_transfer import flatten, literal_columns

    for order in orders:
        tape = flatten(literal_columns(tape, order))
    return tape


def grid_inverse(tape, orders):
    from rank_transfer import undo_literal

    for order in reversed(orders):
        tape = undo_literal(tape, order)
    return tape
