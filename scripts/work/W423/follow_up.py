"""Verify the Korean intermediate files and localize the Chinese E5 example."""

import json
from collections import Counter
from itertools import permutations, product, zip_longest
from time import perf_counter

from replay import location, row_differences, serialized_rows, spatial_rows
from sources import INPUT, NUMBERING, OMITTED, OUTPUT, PANEL_SIZES, Paragraphs, file_pin
from sources import column, korean, matching_git_blob


INTERMEDIATES = {
    "eyes.json": ("noita/data/eyes.json", "5c818057891056724636a5b159cd77061b3df3b6"),
    "tri.json": ("noita/data/tri.json", "6f8c54836891c703d7026f0f875d344ac0a14c65"),
    "grid-source.txt": ("noita/scripts/grid.py", "0e92f81628c36a85ba2963cd16a8653f69a1f9eb"),
    "tri-source.txt": ("noita/scripts/tri.py", "73fe1309b9f19bb798e76e015bf8bfe722267e15"),
    "seq-source.txt": ("noita/scripts/seq.py", "5519f7e3e98abae74f6ee05033367390f470c8cc"),
}
EXAMPLE_INTRO = "这样上面这张图就可以编码成一串数字串："


def published_intermediates():
    tree = json.loads((INPUT / "korean-tree.json").read_bytes())["tree"]
    git_blobs = {record["path"]: record["sha"] for record in tree if record["type"] == "blob"}
    for local_name, (path, blob) in INTERMEDIATES.items():
        assert git_blobs[path] == blob
        matching_git_blob(INPUT / local_name, blob)
    eyes = json.loads((INPUT / "eyes.json").read_bytes())
    triangles = json.loads((INPUT / "tri.json").read_bytes())
    return ({name.replace("-", ""): rows for name, rows in eyes.items()},
            {name.replace("-", ""): entry for name, entry in triangles.items()})


def korean_coordinates(rows):
    seen = {}
    for r, entry in enumerate(rows):
        half_column, remainder = divmod(entry["x0"], 6)
        assert remainder == 0
        for col, digit in enumerate(entry["v"]):
            point = (r, half_column + 2 * col)
            assert point not in seen
            seen[point] = digit
    return seen


def triangles_in_coordinate_order(rows):
    cells_by_tri = {}
    for (row, col), digit in spatial_rows(rows).items():
        pair, rank, pos = location(row, col)
        triangle = cells_by_tri.setdefault((pair, rank), {})
        assert pos not in triangle
        triangle[pos] = ((row, col), digit)
    result = []
    for (pair, rank), vertices in sorted(cells_by_tri.items()):
        assert set(vertices) == {0, 1, 2}
        coordinates, digits = zip(*(vertices[index] for index in range(3)))
        result.append((rank % 2, coordinates, digits))
    return result


def number(digits):
    return int("".join(map(str, digits)), 5)


def replay_intermediates(chinese, sequences):
    eyes, triangles = published_intermediates()
    panels = {}
    gap = []
    for name in PANEL_SIZES:
        rows = chinese[name]
        source_rows = eyes.get(name)
        source_triangles = triangles.get(name)
        if source_rows is None or source_triangles is None:
            panels[name] = {"has_rows": source_rows is not None, "has_triangles": source_triangles is not None}
            continue
        expected = {(r, 2 * c + r % 2): digit for (r, c), digit in spatial_rows(rows).items()}
        observed = korean_coordinates(source_rows)
        physical_diff = row_differences(observed, expected)
        for mismatch in physical_diff:
            mismatch["x2"] = mismatch.pop("col")
        chinese_triangles = triangles_in_coordinate_order(rows)
        numeric_diffs = []
        triplet_diffs = []
        for index, (reported, inferred, value) in enumerate(
            zip_longest(source_triangles, chinese_triangles, sequences[name])
        ):
            if reported is None or inferred is None or value is None:
                tri_diff = {"raw_index": index, "missing": [
                    label for label, item in (("tri.json", reported), ("coordinates", inferred),
                                             ("seq.json", value)) if item is None
                ]}
                triplet_diffs.append(tri_diff)
                continue
            stored, face = reported
            if face == "D":
                read = tuple(stored)
                parity = 0
            elif face == "U":
                read = (stored[1], stored[0], stored[2])
                parity = 1
            else:
                raise ValueError(f"Unknown face: {face!r}")
            expected_parity, coords, expected_digits = inferred
            if parity != expected_parity or read != expected_digits:
                triplet_diffs.append({"raw_index": index, "face": face, "coordinates": coords,
                                      "reported": read, "expected": expected_digits})
            if number(read) != value:
                numeric_diffs.append({"raw_index": index, "coordinates": coords,
                                      "reported_value": number(read), "seq_value": value})
            if name == "east1" and index in OMITTED:
                gap.append({"raw_index": index, "source_face": face,
                            "stored_digits": stored, "clockwise_digits": read, "coordinates": coords,
                            "source_row_digits": [observed[r, 2 * c + r % 2] for r, c in coords],
                            "value": value})
        panels[name] = {"pupils_compared": len(expected.keys() & observed.keys()),
                        "row_x0_pixels": [entry["x0"] for entry in source_rows],
                        "source_row_counts": [len(entry["v"]) for entry in source_rows],
                        "coordinate_violations": physical_diff, "triangles_compared": len(source_triangles),
                        "triplet_differences": triplet_diffs, "seq_differences": numeric_diffs}
    return {"horizontal_unit_pixels": 6, "vertical_axis": "ordinal rows only", "panels": panels, "e1_gap": gap}


def unique_windows(sequences, label_run):
    hits = []
    windows = 0
    for name, values in sequences.items():
        for index in range(len(values) - 2):
            windows += 1
            if values[index:index + 3] == label_run:
                hits.append({"panel": name, "raw_index": index})
    return windows, hits


def unnumbered_example(chinese):
    html = (INPUT / "archived-bilibili.html").read_text(encoding="utf-8")
    parser = Paragraphs()
    parser.feed(html[:html.index(NUMBERING)])
    after = parser.paragraphs.index(EXAMPLE_INTRO) + 1
    primary = [tuple(map(int, row)) for row in parser.paragraphs[after].split()]
    reader = (INPUT / "jina-opus.txt").read_text(encoding="utf-8")
    _, scanner = reader.split(EXAMPLE_INTRO, 1)
    numbers, _ = scanner.split("![Image ", 1)
    independent = [tuple(ord(ch) - ord("0") for ch in token) for token in numbers.split()]
    assert primary == independent
    size = sum(map(len, primary))
    name, = [name for name, pupils in PANEL_SIZES.items() if pupils == size]
    return {"maps_to": name, "pupils": size, "row_counts": list(map(len, primary)),
            "exact_match": primary == chinese[name]}


def chinese_worked_example(chinese, article_numbers, sequences):
    e5_prefix = triangles_in_coordinate_order(chinese["east5"])[:4]
    printed = [tuple(map(int, f"{value // 25}{value // 5 % 5}{value % 5}")) for value in article_numbers]
    corrected = [digits for _, _, digits in e5_prefix[:3]]
    cells = []
    for index, ((_, coords, digits), written) in enumerate(zip(e5_prefix, printed)):
        cells.append({
            "raw_index": index, "coordinates": coords, "from_rows": digits, "printed": written,
            "differences": [{"coordinate": coord, "from_rows": a, "printed": b}
                            for coord, a, b in zip(coords, digits, written) if a != b],
        })

    orders = list(permutations(range(3)))
    alternatives = list(product(orders, orders, (False, True)))
    hits = []
    for upper, lower, reverse_order in alternatives:
        order = (1, 0, 3, 2) if reverse_order else (0, 1, 2, 3)
        actual = []
        for index in order[:3]:
            parity, _, digits = e5_prefix[index]
            take = (upper, lower)[parity]
            actual.append(tuple(digits[pos] for pos in take))
        if actual == printed:
            hits.append({"two_upper_order": upper, "two_lower_order": lower,
                         "down_first": reverse_order})
    conserved_from_rows = Counter(digit for digits in corrected for digit in digits)
    printed_counts = Counter(digit for digits in printed for digit in digits)

    windows, window_hits = unique_windows(sequences, article_numbers)
    positive = [number(digits) for digits in corrected]
    windows_repeated, positive_hits = unique_windows(sequences, positive)
    assert windows_repeated == windows and {"panel": "east5", "raw_index": 0} in positive_hits
    return {"first_three": cells, "printed_base5_as_decimal": article_numbers,
            "row_based_decimals": positive, "fixed_geometry_settings": len(alternatives),
            "fixed_geometry_matches": hits, "first_nine_pupil_histogram": dict(sorted(conserved_from_rows.items())),
            "printed_nine_digit_histogram": dict(sorted(printed_counts.items())),
            "raw_windows": windows, "raw_window_matches": window_hits,
            "positive_canonical_window_matches": positive_hits, "unnumbered_example": unnumbered_example(chinese)}


def main():
    started = perf_counter()
    chinese, article_example = column()
    reread, _ = serialized_rows()
    assert chinese == reread
    sequences, _ = korean()
    results = {
        "intermediates": replay_intermediates(chinese, sequences),
        "worked_example": chinese_worked_example(chinese, article_example, sequences),
        "inputs": {name: {**file_pin(INPUT / name), "git_path": path, "git_blob": blob}
                   for name, (path, blob) in INTERMEDIATES.items()},
        "seconds": perf_counter() - started,
    }
    (OUTPUT / "follow_up.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results["worked_example"], indent=2))


if __name__ == "__main__":
    main()
