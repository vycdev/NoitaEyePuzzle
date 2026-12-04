"""Exact consistency and chart-collision certificates for relaxed atlas equations."""

from collections import defaultdict
from itertools import product
import time

import replay as audit
import periodic as primary

FIELD = 83


class TrackedElimination:
    """An echelon basis with the original equation coefficients attached."""

    def __init__(self):
        self.basis = {}

    @staticmethod
    def add_scaled(target, source, scale):
        for index, value in source.items():
            total = (target.get(index, 0) + scale * value) % FIELD
            if total:
                target[index] = total
            else:
                target.pop(index, None)

    def reduce(self, coefficients, rhs=0, combination=None):
        coefficients = dict(coefficients)
        if combination is None:
            combination = {}
        for pivot, (row, constant, terms) in sorted(self.basis.items()):
            multiplier = coefficients.get(pivot, 0)
            if multiplier:
                self.add_scaled(coefficients, row, -multiplier)
                self.add_scaled(combination, terms, -multiplier)
                rhs -= multiplier * constant
        return coefficients, rhs % FIELD, combination

    def add(self, index, coefficients, rhs):
        reduced, constant, terms = self.reduce(coefficients, rhs, {index: 1})
        if not reduced:
            return constant, terms
        pivot = min(reduced)
        inverse = pow(reduced[pivot], -1, FIELD)
        self.basis[pivot] = (
            {k: v * inverse % FIELD for k, v in reduced.items()},
            constant * inverse % FIELD,
            {k: v * inverse % FIELD for k, v in terms.items()},
        )
        return 0, {}


def shape(period, panel_masks, row_offsets, symbolic):
    keys = period * (9 if panel_masks else 1)
    glyphs = keys + (18 if row_offsets else 0)
    width = glyphs + (FIELD if symbolic else 0)
    return keys, glyphs, width


def sparse_system(bodies, atlas, period, panel_masks, row_offsets, symbolic):
    if row_offsets:
        registered = [pair for row in atlas for pair in primary.register([row])[0]]
    else:
        registered = primary.register(atlas)[0]
    keys, glyphs, _ = shape(period, panel_masks, row_offsets, symbolic)
    equations = []
    references = []
    for pair, a, b in primary.observe(bodies, registered):
        left = pair.left[1] % period + (pair.left[0] * period if panel_masks else 0)
        right = pair.right[1] % period + (pair.right[0] * period if panel_masks else 0)
        terms = {left: FIELD - 1, right: 1} if left != right else {}
        rhs = (b - a) % FIELD
        if row_offsets:
            terms[keys + pair.rows[0] - 1] = 1
        if symbolic:
            if a != b:
                terms[glyphs + a] = 1
                terms[glyphs + b] = FIELD - 1
            rhs = 0
        equations.append((terms, rhs))
        references.append((pair.left, pair.right, pair.rows, a, b))
    return equations, references


def sparse_report(equations, glyphs, symbolic):
    solver = TrackedElimination()
    failures = 0
    proof = None
    for i, (row, rhs) in enumerate(equations):
        residual, combination = solver.add(i, row, rhs)
        if residual:
            failures += 1
            if proof is None:
                proof = {"rhs": residual, "weights": combination}
    choices = defaultdict(list)
    if symbolic:
        assert not failures
        for glyph in range(FIELD):
            free, rhs, _ = solver.reduce({glyphs + glyph: 1})
            assert rhs == 0
            choices[tuple(sorted(free.items()))].append(glyph)
        for group in choices.values():
            if len(group) < 2:
                continue
            left, right = group[:2]
            _, _, left_weights = solver.reduce({glyphs + left: 1})
            _, _, right_weights = solver.reduce({glyphs + right: 1})
            solver.add_scaled(right_weights, left_weights, -1)
            proof = {"collision": [left, right], "weights": right_weights}
            break
    return {
        "coefficient_rank": len(solver.basis), "contradiction": bool(failures),
        "forced_equalities": sorted(group for group in choices.values() if len(group) > 1),
    }, proof


def dense_system(bodies, atlas, period, panel_masks, row_offsets, symbolic):
    # Derive incidence rows from the independently parsed atlas intervals and rank differences.
    panel_count = len(bodies) if panel_masks else 1
    mask_columns = period * panel_count
    chart_origin = mask_columns + (18 if row_offsets else 0)
    column_count = chart_origin + (83 if symbolic else 0)
    if row_offsets:
        links = [(left, right, (tag,)) for tag, pairs in atlas.items() for left, right in pairs]
    else:
        links = audit.registration(atlas)
    matrix = [[0] * (column_count + 1) for _ in links]
    references = []
    for i, (left, right, provenance) in enumerate(links):
        panel_a, cell_a = left
        panel_b, cell_b = right
        a, b = bodies[panel_a][cell_a], bodies[panel_b][cell_b]
        zero_a, zero_b = (panel_a * period, panel_b * period) if panel_masks else (0, 0)
        matrix[i][zero_b + cell_b % period] += 1
        matrix[i][zero_a + cell_a % period] -= 1
        if row_offsets:
            matrix[i][mask_columns + provenance[0] - 1] += 1
        if symbolic:
            matrix[i][chart_origin + b] -= 1
            matrix[i][chart_origin + a] += 1
        else:
            matrix[i][-1] = b - a
        references.append((left, right, provenance, a, b))
    return [[value % FIELD for value in row] for row in matrix], references


def dense_report(matrix, glyphs, symbolic):
    matrix = [row.copy() for row in matrix]
    rank = 0
    pivots = {}
    for column in range(len(matrix[0]) - 1):
        chosen = next((index for index in range(rank, len(matrix)) if matrix[index][column]), None)
        if chosen is None:
            continue
        matrix[rank], matrix[chosen] = matrix[chosen], matrix[rank]
        pivot = matrix[rank]
        scale = pow(pivot[column], -1, FIELD)
        nonzero = []
        for j, value in enumerate(pivot):
            if value:
                pivot[j] = value * scale % FIELD
                nonzero.append((j, pivot[j]))
        for i, row in enumerate(matrix):
            if i == rank or not row[column]:
                continue
            factor = row[column]
            for j, value in nonzero:
                row[j] = (row[j] - factor * value) % FIELD
        pivots[column] = rank
        rank += 1

    classes = defaultdict(list)
    if symbolic:
        for glyph in range(FIELD):
            column = glyphs + glyph
            if column not in pivots:
                signature = ((column, 1),)
            else:
                row = matrix[pivots[column]][:-1]
                row[column] = 0
                signature = tuple((i, -value % FIELD) for i, value in enumerate(row) if value)
            classes[signature].append(glyph)
    return {
        "coefficient_rank": rank, "contradiction": any(row[-1] for row in matrix[rank:]),
        "forced_equalities": sorted(group for group in classes.values() if len(group) > 1),
    }


def verify_certificate(proof, dense, glyphs, references, physical):
    width = len(dense[0])
    combination = [0] * width
    for i, w in proof["weights"].items():
        for j, value in enumerate(dense[i]):
            combination[j] = (combination[j] + w * value) % FIELD
    expected = [0] * width
    if "collision" in proof:
        left, right = proof["collision"]
        expected[glyphs + left] = 1
        expected[glyphs + right] = FIELD - 1
    else:
        expected[-1] = proof["rhs"]
    assert combination == expected
    terms = []
    for i, w in sorted(proof["weights"].items()):
        a, b, provenance, g_a, g_b = references[i]
        terms.append([
            w, provenance, [audit.PANELS[a[0]], a[1], g_a], [audit.PANELS[b[0]], b[1], g_b],
            physical[a], physical[b],
        ])
    return {**{k: v for k, v in proof.items() if k != "weights"}, "terms": terms}


def audit_case(bodies, primary_atlas, replay_atlas, period, setting, physical=None):
    panels, drift, symbolic = setting
    _, glyphs, width = shape(period, *setting)
    equations, references = sparse_system(bodies, primary_atlas, period, *setting)
    original, proof = sparse_report(equations, glyphs, symbolic)
    dense, independently_expanded = dense_system(bodies, replay_atlas, period, *setting)
    assert references == independently_expanded and len(dense) == len(equations)
    assert all(len(row) == width + 1 for row in dense)
    independent = dense_report(dense, glyphs, symbolic)
    assert original == independent
    certificate = None
    if proof is not None and physical is not None:
        certificate = verify_certificate(proof, dense, glyphs, independently_expanded, physical)
    return {
        **original, "certificate": certificate, "equations": len(equations),
        "variable_count": width, "independent_replay": True,
    }


def variant_name(panels, offsets, symbolic):
    return "/".join((
        "panel_masks" if panels else "shared_mask",
        "row_differences" if offsets else "literal",
        "symbolic" if symbolic else "sorted",
    ))


def scopes():
    independent, _, _, pooled = audit.layouts()
    same = primary.atlas_rows()
    return pooled, {
        "training": (same[:9], {key: value for key, value in independent.items() if key <= 9}),
        "all_atlas": (same, independent),
    }


def run():
    began = time.monotonic()
    pooled, geometry = scopes()
    calibration = primary.load("calibration")
    settings = list(product((False, True), repeat=3))
    control_counts = defaultdict(int)
    for case, saved in enumerate(calibration["cases"]):
        frames = audit.regenerate(pooled, case, saved)
        for primary_atlas, replay_atlas in geometry.values():
            for arm, variants in (
                ("plant", settings),
                ("independent_origin", [(True, False, symbolic) for symbolic in (False, True)]),
            ):
                for variant in variants:
                    check = audit_case(frames[arm], primary_atlas, replay_atlas, saved["period"], variant)
                    assert not check["contradiction"] and not check["forced_equalities"]
                    control_counts[arm] += 1
    finished_controls = time.monotonic()
    bodies, physical = audit.reconstruct_eye()
    reports = {}
    for period in primary.PERIODS:
        reports[period] = {
            scope: {variant_name(*variant): audit_case(bodies, main, other, period, variant, physical)
                    for variant in settings}
            for scope, (main, other) in geometry.items()
        }
    primary.save("relaxations", {
        "settings_per_scope_and_period": 8, "field": FIELD, "controls": dict(control_counts),
        "control_seconds": finished_controls - began, "elapsed_seconds": time.monotonic() - began,
        "finished": primary.utc(), "periods": reports,
    })
    for period, period_reports in reports.items():
        for scope, scope_reports in period_reports.items():
            print(period, scope)
            for variant, outcome in scope_reports.items():
                certificate = outcome["certificate"]
                witness = (certificate.get("collision", certificate.get("rhs")), len(certificate["terms"])) if certificate else None
                print(variant, "rank", outcome["coefficient_rank"], "certificate", witness,
                      "forced classes", list(map(len, outcome["forced_equalities"])))


if __name__ == "__main__":
    run()
