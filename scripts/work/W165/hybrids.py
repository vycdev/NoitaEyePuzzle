"""Follow-up A. Tie only the orientation or toggle table by wheel distance."""

import hashlib
import itertools
import random
import time

from parity_replay import directed_jump, from_physical_rows
from wheel import BinarySystem, LENGTHS, NAMES, RESULTS, TRAIN, charts, read_csv, write_json


SCOPES = {
    "distance_distance": (False, False),
    "edge_distance": (True, False),
    "distance_edge": (False, True),
    "edge_edge": (True, True),
}
HYBRIDS = ("edge_distance", "distance_edge")


def edge(left, right):
    return min(left, right), max(left, right)


def row_observations(bodies, chart, scope):
    edge_orientation, edge_toggle = SCOPES[scope]
    rows = []
    for cells in bodies:
        row = []
        for left, right in zip(cells, cells[1:]):
            endpoints = edge(left, right)
            if chart is None:
                assert edge_orientation and edge_toggle
                magnitude, sign = None, int(left > right)
            else:
                magnitude, sign = directed_jump(chart, left, right)
            row.append((
                endpoints if edge_orientation else magnitude,
                endpoints if edge_toggle else magnitude,
                sign,
            ))
        rows.append(row)
    return rows


def layout(rows, common):
    symbols = [sorted({obs[i] for row in rows for obs in row}) for i in range(2)]
    elements = (
        [("O", symbol) for symbol in symbols[0]] +
        [("T", symbol) for symbol in symbols[1]] +
        [("S", b) for b in range(1 if common else len(rows))]
    )
    return {element: i for i, element in enumerate(elements)}


class SparseLocalSolver:
    """Use consecutive-sign equations and low pivots in a set-based basis."""

    def __init__(self, equations, variables):
        self.basis = {}
        self.feasible = True
        for terms, rhs in equations:
            terms = set(terms)
            while terms:
                pivot = min(terms)
                if pivot not in self.basis:
                    self.basis[pivot] = terms, rhs
                    break
                reduction, bit = self.basis[pivot]
                terms ^= reduction
                rhs ^= bit
            else:
                self.feasible &= rhs == 0
        self.rank = len(self.basis)
        self.variables = variables

    def witness(self):
        value = set()
        for pivot, (row, sign) in sorted(self.basis.items(), reverse=True):
            if (sign + len(value & row)) % 2:
                value.add(pivot)
        return value


def local_equations(rows, columns, common, count):
    for body, row in enumerate(rows[:count]):
        anchor_o, _, anchor_sign = row[0]
        yield {columns["O", anchor_o], columns["S", 0 if common else body]}, anchor_sign
        for (prev_o, prev_t, prev_sign), (cur_o, _, cur_sign) in zip(row, row[1:]):
            terms = {columns["T", prev_t]}
            if prev_o != cur_o:
                terms.update((columns["O", prev_o], columns["O", cur_o]))
            yield terms, prev_sign ^ cur_sign


def replay(rows, columns, common, count, value):
    for body, row in enumerate(rows[:count]):
        direction = value(columns["S", 0 if common else body])
        for orientation, toggle, sign in row:
            assert value(columns["O", orientation]) ^ direction == sign
            direction ^= value(columns["T", toggle])


def verify_proof(proof, bodies, chart, scope, common):
    allow_edge_o, allow_edge_t = SCOPES[scope]
    sign_xor = 0
    terms = set()
    cells = []
    for body, jump in proof:
        row = bodies[body]
        start, end = row[jump:jump + 2]
        if chart is None:
            distance, sign = None, int(start > end)
        else:
            distance, sign = directed_jump(chart, start, end)
        orientation = tuple(sorted((start, end))) if allow_edge_o else distance
        terms.symmetric_difference_update({("O", orientation), ("S", 0 if common else body)})
        for first, last in zip(row[:jump], row[1:jump + 1]):
            if allow_edge_t:
                toggle = tuple(sorted((first, last)))
            else:
                toggle, _ = directed_jump(chart, first, last)
            terms.symmetric_difference_update({("T", toggle)})
        sign_xor ^= sign
        cells.append([body, jump, start, end, sign])
    assert not terms and sign_xor == 1
    return cells


def assess(bodies, chart, scope, common, count):
    rows = row_observations(bodies, chart, scope)
    columns = layout(rows, common)
    equations, known = {}, {}
    for body, row in enumerate(rows[:count]):
        carried = 1 << columns["S", 0 if common else body]
        for j, (orientation, toggle, sign) in enumerate(row):
            equations[body, j] = carried ^ (1 << columns["O", orientation])
            known[body, j] = sign
            carried ^= 1 << columns["T", toggle]
    prefix = BinarySystem(equations, known, len(columns))
    local = SparseLocalSolver(local_equations(rows, columns, common, count), len(columns))
    assert (prefix.rank, prefix.feasible) == (local.rank, local.feasible)
    proof = None
    if prefix.feasible:
        vector = prefix.witness()
        replay(rows, columns, common, count, lambda column: (vector >> column) & 1)
        local_value = local.witness()
        replay(rows, columns, common, count, lambda column: int(column in local_value))
    else:
        proof = verify_proof(prefix.contradiction, bodies, chart, scope, common)
    return {
        "rows": len(known), "rank": prefix.rank, "variables": len(columns),
        "solutions": prefix.solutions, "proof": proof,
    }


def tiny_census():
    chart = (0, 1, 2)
    bodies = [(0, a, b) for a in (1, 2) for b in chart if b != a]
    counts = {}
    for scope in HYBRIDS + ("edge_edge",):
        counts[scope] = {}
        for common in (False, True):
            feasible = 0
            for packet in itertools.product(bodies, repeat=2):
                observations = row_observations(packet, chart, scope)
                columns = layout(observations, common)
                solutions = 0
                for bits in itertools.product((0, 1), repeat=len(columns)):
                    predicted = []
                    for index, row in enumerate(observations):
                        direction = bits[columns["S", 0 if common else index]]
                        for o, t, sign in row:
                            predicted.append((bits[columns["O", o]] ^ direction) == sign)
                            direction ^= bits[columns["T", t]]
                    solutions += all(predicted)
                actual = assess(packet, chart, scope, common, 2)["solutions"]
                assert solutions == actual
                feasible += bool(solutions)
            counts[scope]["common" if common else "free"] = feasible
    return counts


def generate(chart, scope, make_common, seed):
    rng = random.Random(seed)
    size = len(chart)
    half = size // 2
    distance_bits = [rng.randrange(2) for _ in range(half + 1)]
    edge_bits = {}
    common_start = rng.randrange(2)
    results = []
    for length in LENGTHS:
        direction = common_start if make_common else rng.randrange(2)
        where = chart.index(66)
        cells = [66]
        for _ in range(length - 1):
            if scope == "edge_distance":
                choices = []
                for distance in range(1, half + 1):
                    for sign in (0, 1):
                        pos = (where + (-distance if sign else distance)) % size
                        label = edge(chart[where], chart[pos])
                        if label not in edge_bits or edge_bits[label] == (sign ^ direction):
                            choices.append((pos, distance, label, sign))
                assert choices, "no feasible step in hybrid plant"
                where, distance, label, sign = rng.choice(choices)
                edge_bits[label] = sign ^ direction
                direction ^= distance_bits[distance]
            else:
                distance = rng.randint(1, half)
                sign = distance_bits[distance] ^ direction
                pos = (where + (-distance if sign else distance)) % size
                label = edge(chart[where], chart[pos])
                if label not in edge_bits:
                    edge_bits[label] = rng.randrange(2)
                direction ^= edge_bits[label]
                where = pos
            cells.append(chart[where])
        results.append(tuple(cells))
    return tuple(results)


def smoke():
    calibration = []
    for scope in HYBRIDS:
        for i in range(8):
            seed = int.from_bytes(hashlib.sha256(f"W165/hybrid/{scope}/{i}".encode()).digest(), "big")
            label, chart = list(charts().items())[i % len(charts())]
            make_common = i % 2 == 0
            bodies = generate(chart, scope, make_common, seed)
            results = {
                law: {
                    mode: {k: v for k, v in assess(bodies, chart, law, common, len(NAMES)).items()
                           if k != "proof"}
                    for mode, common in (("free", False), ("common", True))
                }
                for law in SCOPES
            }
            assert results[scope]["free"]["solutions"] and results["edge_edge"]["free"]["solutions"]
            if make_common:
                assert results[scope]["common"]["solutions"] and results["edge_edge"]["common"]["solutions"]
            calibration.append({"scope": scope, "case": i, "chart": label, "common_start": make_common,
                                "seed": seed, "results": results})
    return calibration


def main():
    start = time.perf_counter()
    tiny = tiny_census()
    controls = smoke()
    bodies = from_physical_rows()
    assert bodies == read_csv()
    output = []
    abstract = {}
    for mode, common in (("free", False), ("common", True)):
        abstract[mode] = {
            label: assess(bodies, None, "edge_edge", common, count)
            for label, count in (("training", TRAIN), ("all", len(NAMES)))
        }
    for label, chart in charts().items():
        per_edge_flip = {}
        for cells in bodies:
            for a, b in zip(cells, cells[1:]):
                correction = int(a > b) ^ directed_jump(chart, a, b)[1]
                endpoints = edge(a, b)
                assert per_edge_flip.setdefault(endpoints, correction) == correction
        for scope in HYBRIDS + ("edge_edge",):
            for mode, common in (("free", False), ("common", True)):
                case = {"chart": label, "scope": scope, "mode": mode}
                for phase, count in (("training", TRAIN), ("all", len(NAMES))):
                    case[phase] = assess(bodies, chart, scope, common, count)
                    if scope == "edge_edge":
                        expected = abstract[mode][phase]
                        assert all(case[phase][key] == expected[key] for key in ("solutions", "rank"))
                output.append(case)
    path = RESULTS / "hybrids.json"
    write_json(path, {"tiny": tiny, "controls": controls, "eye": output, "numeric_sign": abstract,
                      "seconds": round(time.perf_counter() - start, 6)})
    print(f"{path.name}: {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
