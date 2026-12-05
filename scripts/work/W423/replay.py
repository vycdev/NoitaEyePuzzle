"""Replay physical coordinates from inverse base 5 without the forward packer."""

import csv
import json
import re
from itertools import zip_longest
from time import perf_counter

from sources import INPUT, OMITTED, OUTPUT, PANEL_SIZES, ROOT, archived_quote, file_pin


def serialized_rows():
    html = (INPUT / "archived-bilibili.html").read_text(encoding="utf-8")
    state = html.split("window.__INITIAL_STATE__=", 1)[1]
    detail = json.JSONDecoder().raw_decode(state)[0]["detail"]
    assert detail["id_str"] == "501178020081150100" and detail["basic"]["comment_id_str"] == "10245623"
    modules = {item["module_type"]: item for item in detail["modules"]}
    paragraphs = modules["MODULE_TYPE_CONTENT"]["module_content"]["paragraphs"]
    text_blocks = [
        "".join(node["word"]["words"] for node in part["text"]["nodes"] if "word" in node).strip()
        for part in paragraphs if part.get("text") is not None
    ]
    names = {pupils: name for name, pupils in PANEL_SIZES.items()}
    blocks = {}
    position = next(i for i, block in enumerate(text_blocks) if block.startswith("模式1 一共"))
    for pattern in range(1, 10):
        label = text_blocks[position]
        assert label.startswith(f"模式{pattern} 一共")
        count, = map(int, re.findall(r"\d+", label.split("一共", 1)[1]))
        name = names[count]
        position += 1
        rows = []
        seen = 0
        while seen < count:
            row = text_blocks[position]
            assert row and all(ch in "01234" for ch in row)
            rows.append(tuple(int(ch) for ch in row))
            seen += len(row)
            position += 1
        assert seen == count and name not in blocks
        blocks[name] = rows
    author = modules["MODULE_TYPE_AUTHOR"]["module_author"]
    return blocks, {"opus_id": detail["id_str"], "column_id": detail["basic"]["comment_id_str"],
                    "article_state_pub_ts": int(author["pub_ts"]), "edit_label": author["pub_time"]}


def location(row, col):
    pair, parity = divmod(row, 2)
    tile, offset = divmod(col, 3)
    if parity == 0:
        return (pair, 2 * tile, offset) if offset < 2 else (pair, 2 * tile + 1, 2)
    return (pair, 2 * tile, 2) if offset == 0 else (pair, 2 * tile + 1, 2 - offset)


def slots(rows):
    return {location(row, col): (row, col)
            for row, digits in enumerate(rows) for col in range(len(digits))}


def from_csv_and_json():
    records = {name: [] for name in PANEL_SIZES}
    path = ROOT / "data/derived/trigrams.csv"
    for line in path.read_text(encoding="ascii").splitlines()[1:]:
        name, index, pair, triangle, digits, decimal = next(csv.reader([line]))
        assert int(index) == len(records[name])
        assert int(digits, 5) == int(decimal) and len(digits) == 3
        records[name].append((int(pair), triangle, tuple(map(int, digits))))

    raw = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    coordinates = {}
    for name in PANEL_SIZES:
        coords = {}
        for pupil in raw[name]["glyphs"]:
            coord = (pupil["row"], pupil["col"])
            assert coord not in coords and pupil["x2"] == 2 * coord[1] + coord[0] % 2
            coords[coord] = pupil["orientation"]
        coordinates[name] = coords
    return records, coordinates


def decode(value):
    digits = []
    for _ in range(3):
        value, digit = divmod(value, 5)
        digits.insert(0, digit)
    assert value == 0
    return tuple(digits)


def unpack(recorded, geometry):
    coords = {}
    offset_by_pair = {}
    coords_by_index = []
    for pair, kind, digits in recorded:
        within = offset_by_pair.get(pair, 0)
        assert kind == ("up" if within % 2 == 0 else "down")
        here = tuple(geometry[pair, within, digit] for digit in range(3))
        assert all(coordinate not in coords for coordinate in here)
        coords.update(zip(here, digits))
        coords_by_index.append(here)
        offset_by_pair[pair] = within + 1
    assert len(coords) == len(geometry)
    return coords, coords_by_index


def row_differences(candidate, reference):
    coordinates = sorted(candidate.keys() | reference.keys())
    return [{"row": row, "col": col, "candidate": candidate.get((row, col)),
             "reference": reference.get((row, col))}
            for row, col in coordinates if candidate.get((row, col)) != reference.get((row, col))]


def spatial_rows(rows):
    return {(r, c): value for r, line in enumerate(rows) for c, value in enumerate(line)}


def control_checks(rows, reference, ordered_triangles):
    alternatives = {
        "unchanged": rows,
        "swapped_rows_0_1": [rows[1], rows[0], *rows[2:]],
        "transposed_labels_1_2": [
            tuple(3 - digit if 1 <= digit <= 2 else digit for digit in row) for row in rows
        ],
        "deleted_cell_0_0": [rows[0][1:], *rows[1:]],
    }
    results = {}
    geometry = slots(rows)
    for label, candidate in alternatives.items():
        physical = spatial_rows(candidate)
        diff = row_differences(physical, reference)
        missing = sorted(geometry.keys() - slots(candidate).keys())
        tri_diffs = [
            index for index, tri in enumerate(ordered_triangles)
            if tuple(physical.get(coord) for coord in tri) != tuple(reference[coord] for coord in tri)
        ]
        results[label] = {"cell_differences": len(diff), "first_cell_difference": next(iter(diff), None),
                          "different_raw_indices": tri_diffs,
                          "missing_slots": [{"slot": list(key), "coordinate": list(geometry[key])}
                                            for key in missing]}
    return results


def quote_replay(korean, coords, positions, quote):
    quote_labels = [value - 32 for value in quote]
    index_pairs = [(i, i if i < 61 else i + 2) for i in range(len(quote_labels))]
    assert len(quote_labels) + len(OMITTED) == len(korean)
    kept = all(quote_labels[i] == korean[j] for i, j in index_pairs)
    omitted = [
        {"index": index, "value": korean[index], "positions": positions[index],
         "digits": [coords[pos] for pos in positions[index]]}
        for index in OMITTED
    ]
    assert [
        (row["value"], row["positions"]) for row in omitted
    ] == list(OMITTED.values())
    assert all(decode(item["value"]) == tuple(item["digits"]) for item in omitted)
    return {"matched_retained_indices": sum(quote_labels[i] == korean[j] for i, j in index_pairs),
            "first_literal_difference": next(i for i, (q, v) in enumerate(zip_longest(quote_labels, korean)) if q != v),
            "fixed_pair_match": kept, "omitted": omitted}


def main():
    started = perf_counter()
    chinese, metadata = serialized_rows()
    records, json_coords = from_csv_and_json()
    raw_korean = json.loads((INPUT / "seq.json").read_bytes())
    korean = {name.replace("-", ""): values for name, values in raw_korean.items()}
    panels = {}
    for name, rows in chinese.items():
        geometry = slots(rows)
        assert len(geometry) == sum(map(len, rows))
        csv_coords, csv_tri = unpack(records[name], geometry)
        korean_records = [(pair, kind, decode(value))
                          for (pair, kind, _), value in zip(records[name], korean[name])]
        assert len(korean_records) == len(records[name]) == len(korean[name])
        korean_coords, _ = unpack(korean_records, geometry)
        china_coords = spatial_rows(rows)
        panels[name] = {"row_counts": list(map(len, rows)),
                        "compared": len(china_coords),
                        "csv_vs_derived_json": row_differences(csv_coords, json_coords[name]),
                        "chinese_vs_csv": row_differences(china_coords, csv_coords),
                        "chinese_vs_korean_projection": row_differences(china_coords, korean_coords)}
        if name == "east1":
            controls = control_checks(rows, csv_coords, csv_tri)
            replay = quote_replay(korean[name], korean_coords, csv_tri, archived_quote())
    receipt = {"source_metadata": metadata, "panels": panels, "e1_quote": replay,
               "controls": controls, "seq_json": file_pin(INPUT / "seq.json"),
               "seconds": perf_counter() - started}
    (OUTPUT / "replay.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key != "panels"}, indent=2))


if __name__ == "__main__":
    main()
