"""W086 frozen terminal-class screen. Run from any path with python3 -B."""

import csv
import json
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import prod
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
CSV_PATH = ROOT / "data/derived/trigrams.csv"
RESULTS = ROOT / "results/work/W086"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
CLASS = frozenset((0, 31, 62, 93, 124))
BACKGROUND = (1, 7, 13, 30, 32, 92, 94)


@dataclass(frozen=True)
class Cell:
    index: int
    pair: int
    orientation: str
    digits: str
    value: int

    @property
    def uniform(self):
        a, b, c = self.digits
        return a == b == c


def as_base5(value):
    high_middle, low = divmod(value, 5)
    high, middle = divmod(high_middle, 5)
    return f"{high}{middle}{low}"


def load_csv():
    panels = {name: [] for name in NAMES}
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            record = Cell(int(row["index"]), int(row["row_pair"]), row["type"],
                          row["digits_base5"], int(row["value"]))
            panels[row["message"]].append(record)
    for cells in panels.values():
        assert len(cells) > 25
        for index, cell in enumerate(cells):
            assert cell.index == index
            assert cell.pair >= 0 and cell.orientation in ("up", "down")
            assert len(cell.digits) == 3 and set(cell.digits) <= set("01234")
            assert int(cell.digits, 5) == cell.value
            assert cell.digits == as_base5(cell.value)
            assert cell.uniform == (cell.value in CLASS)
        assert all(left.pair <= right.pair for left, right in zip(cells, cells[1:]))
    return panels


def synthetic(offsets=(), markers=(0, 31, 62, 93), background=BACKGROUND):
    panels = {}
    for panel_index, name in enumerate(NAMES):
        length = 60 + panel_index
        values = [background[index % len(background)] for index in range(length)]
        if panel_index < len(offsets):
            values[length - 1 - offsets[panel_index]] = markers[panel_index]
        assert all(left != right for left, right in zip(values, values[1:]))
        panels[name] = [Cell(index, index // 12, ("up", "down")[index % 2],
                            as_base5(value), value) for index, value in enumerate(values)]
    return panels


def eligible(cells, include_24=False, row_ends=False):
    floor = 24 if include_24 else 25
    terminal_orientation = cells[-1].orientation
    pool = []
    for index in range(floor, len(cells)):
        cell = cells[index]
        if cell.orientation != terminal_orientation:
            continue
        if row_ends and index + 1 < len(cells) and cells[index + 1].pair == cell.pair:
            continue
        pool.append(cell)
    assert pool[-1] == cells[-1]
    return pool


def count_polynomial(counts):
    coefficients = [1]
    denominator = 1
    for hits, total in counts:
        assert 0 <= hits <= total and total > 0
        expanded = [0] * (len(coefficients) + 1)
        for score, coefficient in enumerate(coefficients):
            expanded[score] += coefficient * (total - hits)
            expanded[score + 1] += coefficient * hits
        coefficients = expanded
        denominator *= total
    assert sum(coefficients) == denominator
    return coefficients, denominator


def probability(numerator, denominator):
    reduced = Fraction(numerator, denominator)
    return {"numerator": numerator, "denominator": denominator, "p": float(reduced)}


def screen(panels, **pool_options):
    counts = []
    details = []
    hits = 0
    for name in NAMES:
        cells = panels[name]
        terminal = cells[-1]
        hits += terminal.uniform
        pool = eligible(cells, **pool_options)
        members = [cell for cell in pool if cell.uniform]
        counts.append((len(members), len(pool)))
        details.append({"panel": name, "length": len(cells), "terminal_index": terminal.index,
                        "terminal_pair": terminal.pair, "terminal_orientation": terminal.orientation,
                        "terminal_digits": terminal.digits, "terminal_value": terminal.value,
                        "terminal_uniform": terminal.uniform, "pool_size": len(pool),
                        "member_count": len(members),
                        "members": [[cell.index, cell.digits] for cell in members]})
    coefficients, denominator = count_polynomial(counts)
    numerator = sum(coefficients[hits:])
    assert prod(total for _, total in counts) == denominator
    return {"observed_hits": hits, "exact_upper_tail": probability(numerator, denominator),
            "passes": hits >= 4 and Fraction(numerator, denominator) <= Fraction(1, 20),
            "expected_hits": float(sum(Fraction(count, total) for count, total in counts)),
            "null_coefficients": coefficients, "panels": details}


def write_result(filename, result):
    path = RESULTS / filename
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


def main():
    start = perf_counter()
    candidates = [as_base5(value) for value in range(125)]
    assert {int(digits, 5) for digits in candidates if len(set(digits)) == 1} == CLASS
    assert [int(digits, 5) for digits in candidates] == list(range(125))
    controls = {"terminal": screen(synthetic((0, 0, 0, 0))),
                "middle": screen(synthetic((12, 12, 12, 12))),
                "three_terminals": screen(synthetic((0, 0, 0)))}
    terminal = controls["terminal"]
    middle = controls["middle"]
    threshold = controls["three_terminals"]
    assert terminal["observed_hits"] == 4 and terminal["passes"]
    assert len({row["terminal_value"] for row in terminal["panels"] if row["terminal_uniform"]}) == 4
    assert middle["observed_hits"] == 0 and middle["exact_upper_tail"]["p"] == 1
    assert terminal["null_coefficients"] == middle["null_coefficients"]
    assert threshold["observed_hits"] == 3 and not threshold["passes"]
    panels = load_csv()
    primary = screen(panels)
    include_24 = screen(panels, include_24=True)
    row_edges = screen(panels, row_ends=True)
    full_hist = Counter(cell.value for cells in panels.values() for cell in cells if cell.uniform)
    body_hist = Counter(cell.value for cells in panels.values() for cell in cells[25:] if cell.uniform)
    results = {"primary_menu_size": 1,
               "cell_count": sum(map(len, panels.values())),
               "post_24_count": sum(len(cells) - 25 for cells in panels.values()),
               "class_values": sorted(CLASS), "class_full_histogram": dict(sorted(full_hist.items())),
               "class_post_24_histogram": dict(sorted(body_hist.items())),
               "controls": controls, "primary": primary,
               "diagnostic_index_24_included": include_24, "diagnostic_row_pair_edges": row_edges,
               "elapsed_seconds": perf_counter() - start}
    write_result("terminal.json", results)
    print(json.dumps({key: primary[key] for key in ("observed_hits", "exact_upper_tail", "passes")}))


if __name__ == "__main__":
    main()
