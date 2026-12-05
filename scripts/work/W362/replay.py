"""Rebuild W362 vertices directly from rows and check the extraction receipt."""

import csv
import hashlib
import json
from itertools import combinations, zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W362"
ORDER = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


def independent_weave(rows):
    """Interleave real pupils by parity, then divide the x2 stream into triples."""
    for top in range(0, len(rows), 2):
        woven = []
        for col, (a, b) in enumerate(zip_longest(rows[top], rows[top + 1])):
            if a is not None:
                woven.append([top, 2 * col, a])
            if b is not None:
                woven.append([top + 1, 2 * col + 1, b])
        assert [x2 for _, x2, _ in woven] == list(range(len(woven)))
        assert len(woven) % 3 == 0
        for offset in range(0, len(woven), 3):
            left, tip, right = woven[offset:offset + 3]
            assert left[0] == right[0] and tip[0] != left[0]
            if left[0] == top:
                yield top // 2, "up", (left, right, tip)
            else:
                yield top // 2, "down", (right, left, tip)


def scan_up(rows, top, x2):
    for row in range(top - 1, -1, -1):
        col, remainder = divmod(x2 - row % 2, 2)
        if remainder == 0 and 0 <= col < len(rows[row]):
            return [row, x2, rows[row][col]]
    return None


def reconstruct(rows, lookup_shift=0):
    csv_rows = []
    candidates = []
    for index, (pair, kind, vertices) in enumerate(independent_weave(rows)):
        text = "".join(str(point[2]) for point in vertices)
        value = int(text, 5)
        csv_rows.append((str(index), str(pair), kind, text, str(value)))
        if kind == "up":
            left, right, tip = vertices
            candidates.append({
                "index": index,
                "pair": pair,
                "value": value,
                "triangle": [left, right, tip],
                "fourth": scan_up(rows, left[0], tip[1] + lookup_shift),
            })
    return csv_rows, candidates


def marker_read(candidates, marker):
    return [(entry["index"], entry["fourth"]) for entry in candidates[1:]
            if entry["value"] == marker and entry["fourth"] is not None]


def verify_plant():
    rows = [list(map(int, row)) for row in ("231000", "100420", "230230", "100100")]
    canonical, candidates = reconstruct(rows)
    _, shifted = reconstruct(rows, lookup_shift=2)
    marker = int(canonical[0][-1])
    assert candidates[0]["fourth"] is None
    assert marker_read(candidates, marker) == [(4, [1, 1, 1]), (6, [1, 7, 4])]
    assert marker_read(shifted, marker) == [(4, [1, 3, 0]), (6, [1, 9, 2])]


def replay(extracted):
    for path, digest in extracted["inputs_sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as file:
        canonical = list(csv.reader(file))[1:]
    compared_csv = []
    strings = {}
    checked_points = 0
    checked_down_tips = 0
    selected_fourths = 0
    for name in ORDER:
        message = messages[name]
        rows = message["rows"]
        rows_read, candidates = reconstruct(rows)
        compared_csv.extend([name, *row] for row in rows_read)
        panel = extracted["panels"][name]
        assert panel["down_tips"] == candidates, name
        marker = int(rows_read[0][-1])
        matches = marker_read(candidates, marker)
        assert panel["marker"] == marker
        assert panel["selected"] == [index for index, _ in matches]
        later = [int(index) for index, _, _, _, value in rows_read[1:] if int(value) == marker]
        assert panel["later_match_indices"] == later
        by_row = {(row, 2 * col + row % 2): digit
                  for row, line in enumerate(rows) for col, digit in enumerate(line)}
        by_point = {(g["row"], g["x2"]): g["orientation"] for g in message["glyphs"]}
        assert len(by_row) == len(by_point) == len(message["glyphs"])
        assert by_row == by_point
        output = "".join(str(point[2]) for _, point in matches)
        pairs = list(combinations(output, 2))
        assert panel["output"] == output and panel["pairs"] == len(pairs)
        assert panel["collisions"] == sum(a == b for a, b in pairs)
        strings[name] = output
        checked_points += len(by_row)
        checked_down_tips += len(candidates)
        selected_fourths += len(matches)
    assert compared_csv == canonical
    columns = {
        side: ["".join(col) for col in zip_longest(
            *(strings[name] for name in ORDER if name.startswith(side)), fillvalue=".")]
        for side in ("east", "west")
    }
    assert extracted["display_columns"] == columns
    return {
        "points": checked_points,
        "canonical_triangles": len(canonical),
        "all_down_tip_lookups": checked_down_tips,
        "selected_fourths": selected_fourths,
        "strings": strings,
        "display_columns": columns,
    }


def main():
    verify_plant()
    result = replay(json.loads((OUT / "extraction.json").read_text()))
    (OUT / "replay.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
