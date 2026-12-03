"""Find forced label collisions under the registered exact-copy premises."""

import hashlib
import json
import random
import re
import time
from collections import Counter, defaultdict
from dataclasses import dataclass

from framing import FRAMES
from screen import CSV_PATH, MODULUS, NOTE, RESULT, ROOT, SEED, read_bodies, write_json

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
PERIOD = 20
CHART_SIZE = 83
VARIABLES = CHART_SIZE + PERIOD


@dataclass(frozen=True)
class Window:
    identifier: str
    left: str
    start_left: int
    right: str
    start_right: int
    width: int


@dataclass(frozen=True)
class Cell:
    a: int
    b: int
    p: int
    q: int


def read_windows():
    pattern = (
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / "
        r"([EW]\d) \[(\d+),(\d+)\) \|"
    )
    windows = []
    for pid, left, start, stop, right, begin, end in re.findall(
        pattern, ATLAS.read_text(encoding="utf-8"), flags=re.M
    ):
        width = int(stop) - int(start)
        assert width == int(end) - int(begin)
        left_body = {"E": "east", "W": "west"}[left[0]] + left[1:]
        right_body = {"E": "east", "W": "west"}[right[0]] + right[1:]
        windows.append(Window(pid, left_body, int(start), right_body, int(begin), width))
    assert [window.identifier for window in windows] == [f"P{i:02}" for i in range(1, 19)]
    return windows


def clock_origins(bodies, skip, carry):
    offset = 0
    origins = {}
    for name, row in bodies.items():
        origins[name] = offset - int(skip)
        if carry:
            offset += len(row) - int(skip)
    return origins


def aligned_cells(window, bodies, origins, skip):
    cells = []
    for delta in range(window.width):
        i = window.start_left + delta
        j = window.start_right + delta
        assert i >= int(skip) and j >= int(skip)
        cells.append(Cell(
            bodies[window.left][i], bodies[window.right][j],
            (origins[window.left] + i) % PERIOD, (origins[window.right] + j) % PERIOD,
        ))
    return cells


def add_scaled(target, source, factor):
    for index, value in source.items():
        total = (target.get(index, 0) + factor * value) % MODULUS
        if total:
            target[index] = total
        else:
            target.pop(index, None)


def equation(cell):
    row = {}
    for column, sign in ((cell.b, 1), (cell.a, -1), (CHART_SIZE + cell.p, 1),
                         (CHART_SIZE + cell.q, -1)):
        add_scaled(row, {column: sign}, 1)
    return row


def row_basis(cells, indices):
    basis = {}
    for index in indices:
        row = equation(cells[index])
        proof = {index: 1}
        while row:
            pivot = min(row)
            if pivot not in basis:
                inverse = pow(row[pivot], -1, MODULUS)
                basis[pivot] = ({i: c * inverse % MODULUS for i, c in row.items()},
                                {i: c * inverse % MODULUS for i, c in proof.items()})
                break
            known, certificate = basis[pivot]
            factor = -row[pivot]
            add_scaled(row, known, factor)
            add_scaled(proof, certificate, factor)
    return basis


def forced_collision(cells, indices):
    """Return a sparse combination forcing chart(b) - chart(a) = 0."""
    for index in indices:
        cell = cells[index]
        if cell.p == cell.q and cell.a != cell.b:
            return {"labels": [cell.a, cell.b], "coefficients": [[index, 1]]}
    basis = row_basis(cells, indices)
    signatures = {}
    for column in range(VARIABLES - 1, -1, -1):
        signature = {column: 1}
        if column in basis:
            signature = {}
            for other, coefficient in basis[column][0].items():
                if other != column:
                    add_scaled(signature, signatures[other], -coefficient)
        signatures[column] = signature
    seen = {}
    for b in sorted({label for index in indices for label in (cells[index].a, cells[index].b)}):
        signature = tuple(sorted(signatures[b].items()))
        if signature not in seen:
            seen[signature] = b
            continue
        a = seen[signature]
        target = {a: MODULUS - 1, b: 1}
        combination = {}
        while target:
            pivot = min(target)
            row, proof = basis[pivot]
            factor = target[pivot]
            add_scaled(target, row, -factor)
            add_scaled(combination, proof, factor)
        return {"labels": [a, b], "coefficients": sorted(combination.items())}
    return None


def disjoint_certificates(cells):
    indices = set(range(len(cells)))
    output = []
    while indices:
        contradiction = forced_collision(cells, sorted(indices))
        if contradiction is None:
            break
        output.append(contradiction)
        indices.difference_update(index for index, _ in contradiction["coefficients"])
    return output


def sorted_bound(cells, chart):
    ranks = {label: rank for rank, label in enumerate(chart)}
    differences = defaultdict(Counter)
    for cell in cells:
        difference = (ranks[cell.b] - ranks[cell.a]) % MODULUS
        differences[cell.p, cell.q][difference] += 1
    return sum(
        sum(counts.values()) - (counts[0] if p == q else max(counts.values()))
        for (p, q), counts in differences.items()
    )


def check_control_certificate(cells, proof):
    assert proof is not None
    lhs = Counter()
    for index, weight in proof["coefficients"]:
        cell = cells[index]
        lhs["glyph", cell.b] += weight
        lhs["glyph", cell.a] -= weight
        lhs["phase", cell.p] += weight
        lhs["phase", cell.q] -= weight
    a, b = proof["labels"]
    assert a != b
    assert {key: value % MODULUS for key, value in lhs.items() if value % MODULUS} == {
        ("glyph", a): MODULUS - 1, ("glyph", b): 1,
    }


def tiny_controls():
    impossible = [
        [Cell(4, 9, 0, 0)],
        [Cell(1, 2, 0, 1), Cell(2, 1, 0, 1)],
        [Cell(1, 2, 0, 1), Cell(2, 3, 0, 1), Cell(3, 1, 0, 1)],
    ]
    possible = [
        [Cell(4, 4, 0, 0)],
        [Cell(4, 7, 0, 1), Cell(7, 10, 0, 1)],
    ]
    for cells in impossible:
        check_control_certificate(cells, forced_collision(cells, range(len(cells))))
    for cells in possible:
        assert forced_collision(cells, range(len(cells))) is None
        assert sorted_bound(cells, range(CHART_SIZE)) == 0
    return {"compatible": len(possible), "impossible": len(impossible)}


def planted_pair(seed, replicate):
    rng = random.Random(seed)
    start = rng.randrange(PERIOD)
    equal = replicate % 2 == 0
    target_start = (start + (0 if equal else rng.randrange(1, PERIOD))) % PERIOD
    width = rng.randrange(25, 35)
    shifts = [rng.randrange(MODULUS) for _ in range(PERIOD)]
    chart = list(range(CHART_SIZE))
    sorted_chart = replicate % 4 < 2
    if not sorted_chart:
        rng.shuffle(chart)
    ranks_left, ranks_right = [], []
    cells = []
    for delta in range(width):
        p = (start + delta) % PERIOD
        q = (target_start + delta) % PERIOD
        choices = [
            plain for plain in range(MODULUS)
            if (not ranks_left or (plain + shifts[p]) % MODULUS != ranks_left[-1])
            and (not ranks_right or (plain + shifts[q]) % MODULUS != ranks_right[-1])
            and (delta != PERIOD or (plain + shifts[p]) % MODULUS != ranks_left[0])
        ]
        plain = rng.choice(choices)
        ranks_left.append((plain + shifts[p]) % MODULUS)
        ranks_right.append((plain + shifts[q]) % MODULUS)
        cells.append(Cell(chart[ranks_left[-1]], chart[ranks_right[-1]], p, q))
    if equal:
        relabel = [(label + 1) % MODULUS for label in range(CHART_SIZE)]
    else:
        relabel = list(range(CHART_SIZE))
        a = cells[0].a
        b = cells[PERIOD].a
        assert a != b
        relabel[a], relabel[b] = b, a
    negative = [Cell(cell.a, relabel[cell.a], cell.p, cell.q) for cell in cells]
    return cells, negative, sorted_chart


def controls():
    tiny = tiny_controls()
    rng = random.Random(SEED)
    for _ in range(198):
        rng.getrandbits(64)
    seeds = []
    for replicate in range(48):
        seed = rng.getrandbits(64)
        seeds.append(seed)
        positive, negative, sorted_chart = planted_pair(seed, replicate)
        assert forced_collision(positive, range(len(positive))) is None
        if sorted_chart:
            assert sorted_bound(positive, range(CHART_SIZE)) == 0
        check_control_certificate(negative, forced_collision(negative, range(len(negative))))
        assert sorted_bound(negative, range(CHART_SIZE)) > 0
    return {"tiny": tiny, "positive_windows": 48, "sorted_positive_windows": 24,
            "negative_windows": 48, "seeds": seeds}


def analyze_windows(bodies, chart, windows):
    output = {}
    for frame, (skip, carry) in FRAMES.items():
        origins = clock_origins(bodies, skip, carry)
        all_cells = []
        details = {}
        for window in windows:
            cells = aligned_cells(window, bodies, origins, skip)
            all_cells.extend(cells)
            details[window.identifier] = {
                "width": window.width,
                "phase_difference": (cells[0].q - cells[0].p) % PERIOD,
                "same_phase_differences": sum(cell.p == cell.q and cell.a != cell.b for cell in cells),
                "sorted_chart_mismatch_lower_bound": sorted_bound(cells, chart),
                "independent_collision_certificates": disjoint_certificates(cells),
            }
        output[frame] = {
            "windows": details,
            "pooled_collision": forced_collision(all_cells, range(len(all_cells))),
        }
    return output


def main():
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("## Follow-up 2 —", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    plants = controls()
    windows = read_windows()
    _, bodies, chart = read_bodies(CSV_PATH.read_bytes())
    output = analyze_windows(bodies, chart, windows)
    receipt = {
        "command": "python3 -B scripts/work/W073/copies.py",
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "atlas_sha256": hashlib.sha256(ATLAS.read_bytes()).hexdigest(),
        "controls": plants,
        "frames": output,
        "elapsed_seconds": time.perf_counter() - begin,
    }
    write_json(RESULT / "copies.json", receipt)
    print(json.dumps({
        frame: {
            "sorted_chart_contradictions": sum(bool(item["sorted_chart_mismatch_lower_bound"])
                                               for item in details["windows"].values()),
            "arbitrary_chart_contradictions": sum(bool(item["independent_collision_certificates"])
                                                  for item in details["windows"].values()),
            "pooled_contradiction": bool(details["pooled_collision"]),
        }
        for frame, details in output.items()
    }, indent=2))


if __name__ == "__main__":
    main()
