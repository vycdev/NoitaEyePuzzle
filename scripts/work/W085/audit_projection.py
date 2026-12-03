"""Audit the pinned vectorizer without executing its downloaded source."""

import ast
import csv
import hashlib
import itertools
import json
import math
import sys
import time
from collections import Counter
from dataclasses import dataclass
from functools import cmp_to_key
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import corpus

GENERATED = ROOT / "generated/work_W085"
RESULTS = ROOT / "results/work/W085"
SOURCE_HASH = "c3749c8497060c9a685ae3de1c976befcfb29be0015adc3d8a12a765b4151f81"


@dataclass(frozen=True)
class Group:
    row_pair: int
    direction: str
    coordinates: tuple

    def digits(self, grid):
        return tuple(grid[row, col] for row, col in self.coordinates)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_source_tables():
    source = GENERATED / "eyeVectorizer.py.txt"
    assert sha256(source) == SOURCE_HASH, "unexpected vectorizer source bytes"
    tables = {}
    for statement in ast.parse(source.read_text(encoding="utf-8")).body:
        if isinstance(statement, ast.Assign) and isinstance(statement.targets[0], ast.Name):
            name = statement.targets[0].id
            if name in {"eyeMap", "vecEncodeMap"}:
                tables[name] = ast.literal_eval(statement.value)
    return tables["eyeMap"], tables["vecEncodeMap"]


def project_source(digits, eye_map, code_map):
    vectors = [eye_map[digit] for digit in digits]
    average = tuple(float(sum(vector[axis] for vector in vectors)) / len(vectors)
                    for axis in (0, 1))
    magnitude = math.sqrt(sum(component * component for component in average))
    normalized = tuple((1.0 / magnitude) * component for component in average) if magnitude else average
    rounded = tuple(round(component, 2) for component in normalized)
    return code_map[rounded]


def primitive_ray(x, y):
    divisor = math.gcd(x, y)
    return (x // divisor, y // divisor) if divisor else (0, 0)


def compare_clockwise(left, right):
    left_first_half = left[0] > 0 or left[0] == 0 and left[1] > 0
    right_first_half = right[0] > 0 or right[0] == 0 and right[1] > 0
    if left_first_half != right_first_half:
        return -1 if left_first_half else 1
    cross = left[1] * right[0] - left[0] * right[1]
    return (cross < 0) - (cross > 0)


def integer_ray_codes():
    # Up to three unit steps plus centers produce the entire radius-three diamond.
    rays = {primitive_ray(x, y) for x in range(-3, 4) for y in range(-3, 4)
            if 0 < abs(x) + abs(y) <= 3}
    ordered = sorted(rays, key=cmp_to_key(compare_clockwise))
    return {(0, 0): 0, **{ray: rank for rank, ray in enumerate(ordered, start=1)}}


def project_integer(digits, ray_codes):
    x = digits.count(2) - digits.count(4)
    y = digits.count(1) - digits.count(3)
    return ray_codes[primitive_ray(x, y)]


def source_groups(rows):
    for upper in range(0, len(rows), 2):
        trigram = 0
        while (trigram // 2) * 3 + 2 < len(rows[upper]):
            col = (trigram // 2) * 3
            if trigram % 2:
                yield Group(upper // 2, "down",
                            ((upper, col + 2), (upper + 1, col + 1), (upper + 1, col + 2)))
            else:
                yield Group(upper // 2, "up",
                            ((upper, col), (upper, col + 1), (upper + 1, col)))
            trigram += 1


def row_grid(rows):
    return {(row, col): value for row, line in enumerate(rows) for col, value in enumerate(line)}


def geometry_grid(glyphs):
    grid = {}
    for glyph in glyphs:
        row = glyph["row"]
        col, remainder = divmod(glyph["x2"] - row % 2, 2)
        assert col == glyph["col"] and remainder == 0 and (row, col) not in grid
        grid[row, col] = glyph["orientation"]
    return grid


def geometry_groups(triangles):
    blocks = {}
    for triangle in triangles:
        col = min(col for _, col in triangle["coordinates"])
        block = triangle["row_pair"], col // 3
        blocks.setdefault(block, []).append(triangle)

    retained = []
    omitted = []
    for block in blocks.values():
        directions = [triangle["type"] for triangle in block]
        if directions == ["up", "down"]:
            retained.extend(block)
        else:
            assert directions == ["up"], block
            omitted.extend(block)
    return retained, omitted


def geometry_coordinates(triangle):
    coordinates = tuple(map(tuple, triangle["coordinates"]))
    # The source reverses the canonical digit order for downward triangles.
    return coordinates if triangle["type"] == "up" else coordinates[::-1]


def pairs_and_tail(codes):
    pairs = list(zip(codes[::2], codes[1::2]))
    return pairs, codes[2 * len(pairs):]


def decimal_pair(left, right):
    return int(str(left) + str(right))


def controls(eye_map, code_map, ray_codes):
    abstract = {}
    for digits in itertools.product(range(5), repeat=3):
        value = project_source(digits, eye_map, code_map)
        assert value == project_integer(digits, ray_codes), digits
        abstract[digits] = value
    expected_witnesses = sorted(set(itertools.permutations((1, 1, 4))))
    assert [digits for digits, code in abstract.items() if code == 16] == expected_witnesses
    cardinals = {(0, 0, 0): 0, (1, 3, 0): 0, (2, 4, 0): 0,
                 (1, 0, 0): 1, (2, 0, 0): 5, (3, 0, 0): 9, (4, 0, 0): 13}
    assert all(abstract[digits] == code for digits, code in cardinals.items())

    closed = [[1, 1, 2], [4, 0, 0]]
    partial = [[1, 1, 2, 2, 4], [4, 0, 0, 3]]
    groups = list(source_groups(closed))
    assert list(source_groups(partial)) == groups
    assert [project_source(group.digits(row_grid(closed)), eye_map, code_map)
            for group in groups] == [16, 5]
    assert set(itertools.chain.from_iterable(group.coordinates for group in groups)) == set(row_grid(closed))
    canonical = corpus.triangles(partial)
    retained, omitted = geometry_groups(canonical)
    assert len(retained) == 2 and len(omitted) == 1
    assert omitted[0]["coordinates"] == [[0, 3], [0, 4], [1, 3]]
    assert project_integer(tuple(omitted[0]["digits"]), ray_codes) == 9
    pairs, tail = pairs_and_tail([4, 1, 6])
    assert pairs == [(4, 1)] and tail == [6]
    assert decimal_pair(*pairs[0]) == 41 and int("41", 16) == 65

    return {
        "abstract_triples": len(abstract),
        "abstract_code_histogram": dict(sorted(Counter(abstract.values()).items())),
        "abstract_code16_triples": expected_witnesses,
        "zero_and_cardinal_controls": len(cardinals),
        "closed_odd_width_row_pair": {"rows": closed, "codes": [16, 5], "covered_cells": 6},
        "partial_odd_width_row_pair": {"rows": partial, "used_cells": 6, "omitted_triangle": omitted[0]},
        "decimal_and_odd_code_control": {"codes": [4, 1, 6], "decimal": 41, "hexadecimal": 65, "tail": [6]},
    }


def audit(name, archive, eye_map, code_map, ray_codes):
    rows = archive["rows"]
    grid = row_grid(rows)
    second_grid = geometry_grid(archive["glyphs"])
    assert second_grid == grid
    assert "".join("".join(map(str, row)) + "5" for row in rows) == archive["rendered_stream"]
    triangles = corpus.triangles(rows)
    assert triangles == archive["trigrams"]
    assert [triangle["value"] for triangle in triangles] == archive["values"]

    retained, omitted = geometry_groups(triangles)
    predicted = list(source_groups(rows))
    assert len(predicted) == len(retained)
    code_counts = Counter()
    cells_used = Counter()
    code16 = []
    pair_rows = []

    for row_pair, (upper, lower) in enumerate(zip(rows[::2], rows[1::2])):
        pair_rows.append({"row_pair": row_pair, "physical_row_lengths": [len(upper), len(lower)],
                          "projected_codes": 0, "omitted_cells": 0})

    for source_index, (group, triangle) in enumerate(zip(predicted, retained)):
        coordinates = geometry_coordinates(triangle)
        assert group.coordinates == coordinates
        assert (group.row_pair, group.direction) == (triangle["row_pair"], triangle["type"])
        digits = group.digits(grid)
        canonical_digits = triangle["digits"]
        assert digits == tuple(canonical_digits if group.direction == "up" else canonical_digits[::-1])
        assert digits == tuple(second_grid[coordinate] for coordinate in coordinates)
        code = project_source(digits, eye_map, code_map)
        assert code == project_integer(tuple(canonical_digits), ray_codes)
        cells_used.update(group.coordinates)
        code_counts[code] += 1
        pair_rows[group.row_pair]["projected_codes"] += 1
        if code == 16:
            code16.append({"source_index": source_index, "trigram_index": triangle["index"],
                           "row_pair": group.row_pair, "direction": group.direction,
                           "source_coordinates": group.coordinates, "source_digits": digits,
                           "canonical_value": triangle["value"], "code": code})

    omitted_cells = set(grid) - cells_used.keys()
    assert all(multiplicity == 1 for multiplicity in cells_used.values())
    assert omitted_cells == {tuple(coordinate) for triangle in omitted for coordinate in triangle["coordinates"]}
    tail_witnesses = []
    for triangle in omitted:
        coordinates = list(map(tuple, triangle["coordinates"]))
        assert [grid[coordinate] for coordinate in coordinates] == triangle["digits"]
        pair_rows[triangle["row_pair"]]["omitted_cells"] += len(coordinates)
        tail_witnesses.append({
            **triangle,
            "projected_code_if_restored": project_integer(tuple(triangle["digits"]), ray_codes),
        })

    assert all(row["projected_codes"] % 2 == 0 for row in pair_rows)
    return {"panel": name, "physical_cells": len(grid), "physical_trigrams": len(triangles),
            "projected_cells": len(cells_used), "projected_trigrams": len(predicted),
            "code_histogram": dict(sorted(code_counts.items())), "row_pairs": pair_rows,
            "code16": code16, "omitted_tails": tail_witnesses}


def check_csv(messages):
    path = ROOT / "data/derived/trigrams.csv"
    with path.open(newline="", encoding="utf-8") as handle:
        stored = list(csv.DictReader(handle))
    expected = []
    for name in corpus.NAMES:
        for triangle in messages[name]["trigrams"]:
            expected.append({
                "message": name, "index": str(triangle["index"]), "row_pair": str(triangle["row_pair"]),
                "type": triangle["type"], "digits_base5": "".join(map(str, triangle["digits"])),
                "value": str(triangle["value"]),
            })
    assert stored == expected
    return len(stored)


def panel_name(name):
    return name[0].upper() + name[-1]


def main():
    start = time.perf_counter()
    eye_map, code_map = read_source_tables()
    ray_codes = integer_ray_codes()
    passed = controls(eye_map, code_map, ray_codes)
    print(f"Controls passed before loading the panels: {passed['abstract_triples']} triples", flush=True)

    messages = corpus.load()
    csv_rows = check_csv(messages)
    panels = [audit(panel_name(name), messages[name], eye_map, code_map, ray_codes) for name in corpus.NAMES]
    assert sum(panel["physical_trigrams"] for panel in panels) == csv_rows
    input_paths = [
        GENERATED / "eyeVectorizer.py.txt",
        ROOT / "data/derived/messages.json",
        ROOT / "data/derived/trigrams.csv",
        ROOT / "scripts/corpus.py",
    ]
    method_page = GENERATED / "author-method.html"
    if method_page.is_file():
        input_paths.insert(1, method_page)
    receipt = {
        "inputs": {str(path.relative_to(ROOT)): {"bytes": path.stat().st_size, "sha256": sha256(path)}
                   for path in input_paths},
        "controls": passed,
        "panels": panels,
        "csv_trigrams_checked": csv_rows,
        "runtime_seconds": round(time.perf_counter() - start, 6),
    }
    (RESULTS / "projection.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("Panel cells retained/physical, projected groups, code-16 count and omitted groups:")
    for panel in panels:
        print(panel["panel"], panel["projected_cells"], panel["physical_cells"],
              panel["projected_trigrams"], len(panel["code16"]), len(panel["omitted_tails"]))
    print(f"Replay passed in {receipt['runtime_seconds']:.6f}s")


if __name__ == "__main__":
    main()
