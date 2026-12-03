"""Verify contradictions without solving for any strip permutations or phases."""

import json
import random
import time
from collections import Counter
from itertools import product

import pair_origins as origins
import projective
import replay
import trial


P = 83


def add_scaled(target, source, scale, modulus):
    for column, value in source.items():
        coefficient = (target.get(column, 0) + scale * value) % modulus
        if coefficient:
            target[column] = coefficient
        else:
            target.pop(column, None)


class RowSpan:
    def __init__(self, modulus):
        self.basis = {}
        self.modulus = modulus

    def reduce(self, terms, rhs, trace=None):
        terms = dict(terms)
        p = self.modulus
        for pivot in sorted(self.basis):
            weight = terms.get(pivot, 0)
            if not weight:
                continue
            vector, value, support = self.basis[pivot]
            add_scaled(terms, vector, -weight, p)
            rhs = (rhs - weight * value) % p
            if trace is not None:
                add_scaled(trace, support, -weight, p)
        return terms, rhs

    def insert(self, terms, rhs, row_index):
        trace = {row_index: 1}
        terms, value = self.reduce(terms, rhs, trace)
        if not terms:
            return trace if value else None
        pivot = min(terms)
        inverse = pow(terms[pivot], -1, self.modulus)
        p = self.modulus
        self.basis[pivot] = ({i: n * inverse % p for i, n in terms.items()},
                             value * inverse % p,
                             {i: n * inverse % p for i, n in trace.items()})
        return None


def rank_test(equations, lane_groups, modulus=P):
    basis = RowSpan(modulus)
    for index, (terms, rhs) in enumerate(equations):
        inconsistent = basis.insert(terms, rhs, index)
        if inconsistent is not None:
            return "inconsistent", inconsistent, {}
    for group in lane_groups:
        signatures = {}
        for variable in group:
            terms, value = basis.reduce({variable: 1}, 0)
            key = tuple(sorted(terms.items())), value
            if key in signatures:
                target = {variable: 1, signatures[key]: modulus - 1}
                trace = {}
                assert basis.reduce(target, 0, trace) == ({}, 0)
                return "forced_alias", {i: -n % modulus for i, n in trace.items()}, target
            signatures[key] = variable
    return "neither", {}, {}


def verify(equations, status, support, target, modulus=P):
    if status == "neither":
        assert not support and not target
        return
    terms, rhs = {}, 0
    for index, weight in support.items():
        expr, value = equations[index]
        for column, coefficient in expr.items():
            terms[column] = terms.get(column, 0) + coefficient * weight
        rhs += weight * value
    combined = {column: value % modulus for column, value in terms.items() if value % modulus}
    if status == "inconsistent":
        assert combined == {} and rhs % modulus != 0
    else:
        assert combined == target and rhs % modulus == 0


def tiny_controls():
    rng = random.Random(trial.MASTER_SEED)
    fixtures = [
        [({0: 1, 1: 2}, 0), ({0: 1, 1: 2}, 1)],
        [({0: 1, 1: 2}, 0)],
        [({0: 1, 1: 2}, 1), ({0: 1, 1: 2}, 1)],
    ]
    for index in range(256):
        injected = (0, 1, 2, 1)
        equations = []
        for _ in range(index % 7):
            terms = {j: weight for j, weight in enumerate(rng.choices(range(3), k=4)) if weight}
            rhs = sum(injected[j] * weight for j, weight in terms.items()) % 3
            equations.append((terms, rhs if index % 2 else rng.randrange(3)))
        fixtures.append(equations)
    counts = Counter()
    for equations in fixtures:
        status, support, target = rank_test(equations, ((0, 1), (2, 3)), 3)
        verify(equations, status, support, target, 3)
        exact = [x for x in product(range(3), repeat=4) if
                 all((sum(x[j] * weight for j, weight in terms.items()) - rhs) % 3 == 0
                     for terms, rhs in equations)]
        if not exact:
            assert status == "inconsistent"
        elif all(x[0] == x[1] for x in exact) or all(x[2] == x[3] for x in exact):
            assert status == "forced_alias"
        else:
            assert status == "neither"
        counts[status] += 1
    return dict(counts)


def build_equation(row, layout, directions, slope, independent_phases, ranks):
    left, i, right, j = row
    lo, ro = (layout[origins.BODY_INDEX[name]] for name in (left, right))
    tl, lane_l = divmod(i - lo, 2)
    tr, lane_r = divmod(j - ro, 2)
    vl = projective.project(ranks[left][2 * tl + lo:2 * tl + lo + 2], directions[lane_l])
    vr = projective.project(ranks[right][2 * tr + ro:2 * tr + ro + 2], directions[lane_r])
    coeff = {}
    add_scaled(coeff, {lane_l * P + vl: 1}, 1, P)
    add_scaled(coeff, {lane_r * P + vr: 1}, -1, P)
    for name, lane, sign in ((left, lane_l, -1), (right, lane_r, 1)):
        base = origins.BODY_INDEX[name]
        phase = 2 * base + lane if independent_phases else base
        add_scaled(coeff, {2 * P + phase: 1}, sign, P)
    rhs = ((1, slope)[lane_l] * tl - (1, slope)[lane_r] * tr) % P
    return coeff, rhs


def raw_equations(ranks, windows, layout, directions, slope, independent_phases):
    by_coordinate = {}
    for window in windows:
        label, left, _, right, _, _ = window
        lo, ro = (layout[origins.BODY_INDEX[name]] for name in (left, right))
        for lane in origins.row_cells(ranks, window, lo, ro):
            for i, j, _, _ in lane:
                ordered = tuple(sorted(((left, i), (right, j))))
                coordinate = (*ordered[0], *ordered[1])
                by_coordinate.setdefault(coordinate, label)
    coords = list(by_coordinate)
    equations = [build_equation(row, layout, directions, slope, independent_phases, ranks) for row in coords]
    return equations, [(by_coordinate[coord], *coord) for coord in coords]


def audit_equation(coordinate, layout, directions, slope, independent_phases, physical):
    _, left, i, right, j = coordinate
    terms = Counter()
    rhs = 0
    for sign, name, cell in ((1, left, i), (-1, right, j)):
        index = origins.BODY_INDEX[name]
        pairs = origins.all_positions(physical[name], layout[index])
        start, lane, pair = pairs[cell]
        a, b = projective.DIRECTIONS[directions[lane]]
        slot = (a * pair[0] + b * pair[1]) % P
        terms[lane * P + slot] += sign
        terms[2 * P + (2 * index + lane if independent_phases else index)] -= sign
        rhs += sign * ((start - layout[index]) // 2) * ((1, slope)[lane])
    return {i: value % P for i, value in terms.items() if value % P}, rhs % P


def check_setting(ranks, physical, windows, layout, directions, slope, independent_phases):
    equations, coords = raw_equations(ranks, windows, layout, directions, slope, independent_phases)
    status, support, target = rank_test(equations, (range(P), range(P, 2 * P)))
    independently = [
        audit_equation(coords[i], layout, directions, slope, independent_phases, physical) for i in support
    ]
    assert independently == [equations[i] for i in support]
    verify(independently, status, dict(enumerate(support.values())), target)
    return {
        "status": status, "equations": len(equations),
        "certificate": [[coefficient, *coords[index]] for index, coefficient in support.items()],
        "target": target,
    }


def build_plant(windows, record):
    rng = random.Random(record["seed"])
    layout, slope = record["origins"], record["slope"]
    mode = rng.randrange(1, 511)
    assert list(mode >> i & 1 for i in range(len(trial.NAMES))) == layout
    source = projective.source_ranks(windows, rng)
    strips = (list(range(P)), list(range(P)))
    for strip in strips:
        rng.shuffle(strip)
    matrix = record["matrix"]
    directions = projective.inverse_directions(matrix)
    ranks = {}
    for (name, body), origin in zip(source.items(), layout):
        phase = rng.randrange(P)
        sequence = body[:origin]
        for t, i in enumerate(range(origin, len(body) - 1, 2)):
            lanes = (
                strips[0][(body[i] + t + phase) % P],
                strips[1][(body[i + 1] + slope * t + phase) % P],
            )
            sequence.extend(sum(a * b for a, b in zip(row, lanes)) % P for row in matrix)
        if len(sequence) < len(body):
            sequence.append(body[-1])
        ranks[name] = sequence
    return ranks, layout, directions, slope


def plant_checks(windows, prior):
    checked = 0
    for record in prior["plants"]:
        ranks, layout, directions, slope = build_plant(windows, record)
        for alternative in (True, False):
            result = check_setting(ranks, ranks, windows, layout, directions, slope, alternative)
            assert result["status"] == "neither"
            checked += 1
    return checked


def surviving_settings(ranks, physical, windows, prior):
    masks = {}
    for (index, row), lo, ro in product(enumerate(windows), (0, 1), (0, 1)):
        _, _, a, _, b, _ = row
        cells = origins.row_cells(ranks, row, lo, ro)
        assert cells == origins.physical_cells(physical, row, lo, ro)
        masks[index, lo, ro] = origins.local_masks(cells, ((a - lo) - (b - ro)) % 2 == 0)

    survivors = []
    for slope_i, slope in enumerate((1, -1)):
        count = 0
        for mode in range(512):
            layout = tuple(mode >> i & 1 for i in range(len(trial.NAMES)))
            compatible = origins.ALL
            for index, (_, left, _, right, _, _) in enumerate(windows):
                lo, ro = (layout[origins.BODY_INDEX[name]] for name in (left, right))
                compatible &= masks[index, lo, ro][slope_i]
                if not compatible:
                    break
            for i in origins.bit_iter(compatible):
                dirs = origins.PAIR_MENU[i]
                assert all(origins.directly_valid(physical, row, layout, dirs, slope) for row in windows)
                survivors.append((layout, slope, dirs))
                count += 1
        assert count == prior["eye"][slope_i]["all_rows_compatible"]
    return survivors


def main():
    started = trial.utc()
    timer = time.perf_counter()
    tiny = tiny_controls()
    windows = trial.read_atlas()
    prior = json.loads((trial.RESULTS / "pair_origins.json").read_text(encoding="utf-8"))
    plants = plant_checks(windows, prior)
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    csv_bytes, json_bytes = trial.CSV.read_bytes(), trial.JSON.read_bytes()
    for path, data in ((trial.CSV, csv_bytes), (trial.JSON, json_bytes),
                       (trial.ATLAS, trial.ATLAS.read_bytes())):
        assert trial.digest(data) == primary["inputs_sha256"][str(path.relative_to(trial.ROOT))]
    sequences = trial.read_eye(csv_bytes)
    physical = replay.read_physical(csv_bytes, json_bytes)
    chart = primary["chart"]
    ranks = {name: [chart.index(x) for x in values[1:]] for name, values in sequences.items()}
    physical_ranks = {
        name: [chart.index(slot["value"]) for slot in slots[1:]]
        for name, (_, slots, _) in physical.items()
    }
    survivors = surviving_settings(ranks, physical_ranks, windows, prior)
    results, certificates = [], {}
    counts = Counter()
    for (layout, slope, directions), independent in product(survivors, (True, False)):
        row = check_setting(ranks, physical_ranks, windows, layout, directions, slope, independent)
        certificate = {"evidence": row.pop("certificate"), "target": row.pop("target")}
        key = json.dumps(certificate, sort_keys=True)
        number = certificates.setdefault(key, len(certificates))
        results.append({"origin_bits": sum(bit << i for i, bit in enumerate(layout)), "slope": slope,
                        "directions": directions, "independent_lane_phases": independent,
                        "certificate_id": number, **row})
        counts[f"{slope:+d}/{independent}/{row['status']}"] += 1
    receipt = {
        "started_utc": started, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W156/simultaneous.py",
        "tiny_controls": tiny, "supplied_plant_checks": plants,
        "status_counts": dict(sorted(counts.items())), "eye": results,
        "certificates": [json.loads(key) for key in certificates],
    }
    trial.save_json(trial.RESULTS / "simultaneous.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in {"eye", "certificates"}},
                     indent=2))


if __name__ == "__main__":
    main()
