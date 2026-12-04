"""Independent physical reconstruction and equality-kernel replay for W216."""

from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
TRAIN = tuple(sorted(NAMES[:6]))
HOLDOUT = NAMES[6:]
RANKS = tuple(range(83))
CORE_LINE = re.compile(
    r"^\| P\d\d \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|"
)


def core_positions():
    covered = {name: set() for name in NAMES}
    rows = 0
    for line in ATLAS.read_text().splitlines():
        match = CORE_LINE.match(line)
        if match:
            a, begin_a, end_a, b, begin_b, end_b = match.groups()
            for name, begin, end in ((a, begin_a, end_a), (b, begin_b, end_b)):
                assert 0 <= int(begin) < int(end) <= LENGTHS[NAMES.index(name)]
                covered[name].update(range(int(begin), int(end)))
            rows += 1
    assert rows == 18
    assert tuple(map(len, covered.values())) == (25, 55, 60, 0, 28, 0, 51, 76, 68)
    return covered


def physical_raw():
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    result = {}
    for name in NAMES:
        key = ("east" if name[0] == "E" else "west") + name[1:]
        record = messages[key]
        rows = record["rows"]
        used = set()
        values = []
        for row in range(0, len(rows), 2):
            for col in range(0, max(len(rows[row]), len(rows[row + 1])), 3):
                up = ((row, col), (row, col + 1), (row + 1, col))
                down = ((row + 1, col + 2), (row + 1, col + 1), (row, col + 2))
                for triangle in (up, down):
                    available = [point for point in triangle if point[1] < len(rows[point[0]])]
                    if not available:
                        continue
                    assert len(available) == 3 and not used.intersection(available)
                    value = 0
                    for y, x in available:
                        digit = rows[y][x]
                        assert 0 <= digit < 5
                        value = 5 * value + digit
                    used.update(available)
                    values.append(value)
        assert len(used) == sum(map(len, rows))
        assert values == record["values"]
        result[name] = tuple(values)
    return result


def rotate_by_clock(step, width=40):
    """Row t maps an uncorrected glyph to a corrected rank."""
    rows = [RANKS]
    for _ in range(1, width):
        previous = rows[-1]
        rows.append(previous[-step:] + previous[:-step] if step else previous)
    return rows


def layout(clauses, first, second, third):
    return tuple(
        (start + index, letter)
        for start, clause in zip((first, second, third), clauses)
        for index, letter in enumerate(clause)
    )


def reference_layouts(clauses):
    for first in range(40):
        for second in range(first + len(clauses[0]), first + len(clauses[0]) + 13):
            for third in range(second + len(clauses[1]), second + len(clauses[1]) + 13):
                trailing = 40 - third - len(clauses[2])
                if trailing in (0, 4, 8):
                    gaps = (second - first - len(clauses[0]), third - second - len(clauses[1]))
                    yield (*gaps, trailing), layout(clauses, first, second, third)


def equality_kernel(letters, ranks):
    return all(
        (letters[i] == letters[j]) == (ranks[i] == ranks[j])
        for i, j in combinations(range(len(letters)), 2)
    )


def reference_scan(bodies, cores, orders):
    """A separate all-pairs replay. Group by observed tuple only after local consistency."""
    results = {}
    terminal = {name: body[-40:] for name, body in bodies.items()}
    for order, clauses in orders.items():
        local_counts = defaultdict(int)
        matches = {}
        for step in (0, 1):
            rotation = rotate_by_clock(step)
            # Check the adjacent LL equality before computing the full equality kernel.
            doubles = {name: {i for i in range(39)
                              if rotation[i][tail[i]] == rotation[i + 1][tail[i + 1]]}
                       for name, tail in terminal.items()}
            for (gap1, gap2, trailing), assignment in reference_layouts(clauses):
                offsets, letters = zip(*assignment)
                ll = next(offsets[i] for i in range(19) if letters[i:i + 2] == ("L", "L"))
                groups = defaultdict(list)
                for name in NAMES:
                    if ll not in doubles[name]:
                        continue
                    corrected = tuple(rotation[i][terminal[name][i]] for i in offsets)
                    if equality_kernel(letters, corrected):
                        local_counts[name] += 1
                        groups[corrected].append(name)
                for corrected, names in groups.items():
                    training = sorted(set(names).intersection(TRAIN))
                    if len(training) < 2:
                        continue
                    chart = dict(zip(letters, corrected))
                    inverse = {rank: letter for letter, rank in chart.items()}
                    assert len(inverse) == len(chart)
                    credited = {}
                    for name in HOLDOUT:
                        if name not in names:
                            continue
                        body = bodies[name]
                        outside = []
                        for i, letter in assignment:
                            raw = terminal[name][i]
                            rank = rotation[i][raw]
                            assert inverse[rank] == letter
                            assert rotation[i].index(chart[letter]) == raw
                            body_cell = len(body) - 40 + i
                            if body_cell not in cores[name]:
                                outside.append(body_cell)
                        if len(outside) >= 8:
                            credited[name] = tuple(outside)
                    distinct = {terminal[name][offsets[0]:] for name in credited}
                    for pair in combinations(training, 2):
                        key = (step, gap1, gap2, trailing, *pair)
                        matches[key] = (chart, credited, len(distinct))
        results[order] = (dict(local_counts), matches)
    return results
