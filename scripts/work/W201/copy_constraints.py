"""Conditional equality certificates for registered copies under the W201 clocks."""

import json
import random
import runpy
import time
from collections import Counter, defaultdict, deque
from itertools import permutations, product
from typing import NamedTuple

import model
import trial


ATLAS = model.ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
SEED = trial.SEED + 4_000_000
BRANCH_CAP = 20_000


class Equation(NamedTuple):
    a: int
    b: int
    panel_a: int
    panel_b: int
    delta: int


def subtract(left, right, multiple, modulus):
    for column, value in right.items():
        coefficient = (left.get(column, 0) - multiple * value) % modulus
        if coefficient:
            left[column] = coefficient
        else:
            left.pop(column, None)


def linear(rows, modulus):
    """Reduce glyph and panel-coordinate equations, tracking provenance."""
    pivots, known, glyphs = {}, set(), set()
    for index, (a, b, pa, pb, delta) in rows:
        coefficients = {}
        subtract(coefficients, {a: 1}, 1, modulus)
        subtract(coefficients, {b: 1}, -1, modulus)
        subtract(coefficients, {modulus + pa: 1}, -1, modulus)
        subtract(coefficients, {modulus + pb: 1}, 1, modulus)
        glyphs.update((a, b))
        known.update(coefficients)
        value, proof = delta, 1 << index
        while coefficients:
            lead = min(coefficients)
            multiplier = coefficients[lead]
            if lead not in pivots:
                inverse = pow(multiplier, -1, modulus)
                normalized = {c: (v * inverse) % modulus for c, v in coefficients.items() if c != lead}
                pivots[lead] = normalized, value * inverse % modulus, proof
                break
            row, constant, ancestry = pivots[lead]
            coefficients.pop(lead)
            subtract(coefficients, row, multiplier, modulus)
            value = (value - multiplier * constant) % modulus
            proof |= ancestry
        else:
            if value:
                return "inconsistent", proof

    extensions = {}
    seen = {}
    for column in sorted(known | glyphs, reverse=True):
        if column in pivots:
            row, constant, proof = pivots[column]
            coefficients = {}
            for other, multiplier in row.items():
                expression, offset, ancestry = extensions[other]
                subtract(coefficients, expression, multiplier, modulus)
                constant = (constant - multiplier * offset) % modulus
                proof |= ancestry
        else:
            coefficients, constant, proof = {column: 1}, 0, 0
        extensions[column] = coefficients, constant, proof
        if column not in glyphs:
            continue
        signature = tuple(sorted(coefficients.items())), constant
        if signature in seen:
            return "collision", proof | seen[signature]
        seen[signature] = proof
    return "compatible", 0


def vector_difference(a, b, modulus):
    return tuple((x - y) % modulus for x, y in zip(a, b))


def vector_sum(a, b, modulus):
    return tuple((x + y) % modulus for x, y in zip(a, b))


def eliminate_cycles(cycles, width, modulus):
    """Dense row reduction on the panel offsets alone."""
    bank = {}
    for equation in cycles:
        reduced = list(equation)
        for column in range(width):
            coefficient = reduced[column]
            if not coefficient:
                continue
            if column not in bank:
                inverse = pow(coefficient, -1, modulus)
                bank[column] = [(value * inverse) % modulus for value in reduced]
                break
            reduced = [(a - coefficient * b) % modulus for a, b in zip(reduced, bank[column])]
        else:
            if reduced[-1]:
                return None
    return bank


def forest(rows, modulus):
    """Cancel glyph coordinates on closed walks before eliminating panel variables."""
    panels = {p for _, row in rows for p in (row.panel_a, row.panel_b)}
    column = {panel: i for i, panel in enumerate(sorted(panels))}
    width = len(panels)
    graph = defaultdict(list)
    positive = []
    for _, (a, b, pa, pb, constant) in rows:
        edge = [0] * (width + 1)
        edge[column[pa]] -= 1
        edge[column[pb]] += 1
        edge[-1] = constant
        graph[a].append((b, edge))
        graph[b].append((a, tuple(-value for value in edge)))
        positive.append((a, b, edge))
    components, potential = {}, {}
    for root in graph:
        if root in potential:
            continue
        potential[root] = (0,) * (width + 1)
        components[root] = root
        pending = deque([root])
        while pending:
            glyph = pending.popleft()
            for other, edge in graph[glyph]:
                if other not in potential:
                    potential[other] = vector_sum(potential[glyph], edge, modulus)
                    components[other] = root
                    pending.append(other)
    cycles = (
        vector_difference(vector_sum(potential[a], edge, modulus), potential[b], modulus)
        for a, b, edge in positive
    )
    bank = eliminate_cycles(cycles, width, modulus)
    if bank is None:
        return "inconsistent"
    signatures = set()
    for glyph, displacement in potential.items():
        residual = displacement
        for column_index, row in sorted(bank.items()):
            multiple = residual[column_index]
            if multiple:
                residual = tuple((a - multiple * b) % modulus for a, b in zip(residual, row))
        signature = (components[glyph], residual)
        if signature in signatures:
            return "collision"
        signatures.add(signature)
    return "compatible"


def proof_ids(proof):
    ids = []
    while proof:
        bit = proof & -proof
        ids.append(bit.bit_length() - 1)
        proof ^= bit
    return tuple(ids)


def verified(rows, modulus):
    state, proof = linear(rows, modulus)
    assert state == forest(rows, modulus)
    witnesses = proof_ids(proof)
    if state != "compatible":
        marked = set(witnesses)
        assert marked
        assert forest(tuple((i, row) for i, row in rows if i in marked), modulus) != "compatible"
    return state, witnesses


def ordered_rows(registrations):
    return tuple(dict.fromkeys(
        (a, lo + i, b, start + i)
        for (_, ((a, lo, hi), (b, start, _))) in registrations
        for i in range(hi - lo)
    ))


def panels_of(points):
    return tuple(sorted({p for a, _, b, _ in points for p in (a, b)}))


def component_rows(registrations):
    unassigned = list(registrations)
    components = []
    while unassigned:
        rows = [unassigned.pop(0)]
        panels = set(panels_of(ordered_rows(rows)))
        previous = -1
        while len(panels) != previous:
            previous = len(panels)
            for row in unassigned[:]:
                connected = set(panels_of(ordered_rows((row,))))
                if connected & panels:
                    panels.update(connected)
                    rows.append(row)
                    unassigned.remove(row)
        components.append(tuple(sorted(rows)))
    return components


def phase_rows(points, packet, steps, chosen):
    clocks = {panel: model.rotations(steps, len(packet[panel]), phase)
              for panel, phase in chosen.items()}
    replay = {panel: tuple(model.stepped(steps[phase:] + steps[:phase], len(packet[panel])))
              for panel, phase in chosen.items()}
    assert clocks == replay
    return tuple(
        (i, Equation(packet[a][t], packet[b][u], a, b, (clocks[b][u] - clocks[a][t]) % model.MODULUS))
        for i, (a, t, b, u) in enumerate(points)
    )


def deletion_test(rows, limit, modulus):
    """Any successful edit must hit each witnessed inconsistent subset."""
    pending = deque([()])
    visited = {()}
    while pending:
        deleted = pending.popleft()
        retained = tuple((i, row) for i, row in rows if i not in deleted)
        state, witnesses = verified(retained, modulus)
        if state == "compatible":
            return len(deleted), len(visited)
        if len(deleted) == limit:
            continue
        for i in witnesses:
            child = tuple(sorted((*deleted, i)))
            if child not in visited:
                if len(visited) >= BRANCH_CAP:
                    return "capped", len(visited)
                visited.add(child)
                pending.append(child)
    return "rejected", len(visited)


def placeable_small(rows, modulus):
    for wheel in permutations(range(modulus)):
        for h in range(modulus):
            offset = {0: 0, 1: h}
            if all((wheel[b] - wheel[a] + offset[pa] - offset[pb] - value) % modulus == 0
                   for _, (a, b, pa, pb, value) in rows):
                return True
    return False


def tiny_controls(rng):
    modulus = 5
    fixture = [
        Equation(0, 0, 0, 1, 0),
        Equation(0, 1, 0, 1, 1),
        Equation(0, 2, 0, 1, 2),
        Equation(3, 4, 0, 1, 2),
    ]
    fits = misses = relaxed = 0
    for cycle in range(96):
        if cycle == 0:
            equations = fixture
        else:
            coordinates = rng.sample(range(modulus), modulus)
            offset = rng.randrange(modulus)
            equations = []
            for _ in range(1 + rng.randrange(12)):
                a, b = rng.randrange(modulus), rng.randrange(modulus)
                value = (coordinates[b] - coordinates[a] - offset) % modulus
                if cycle % 3 == 2 and rng.randrange(3) == 0:
                    value = (value + 1) % modulus
                equations.append(Equation(a, b, 0, 1, value))
            if cycle % 3 == 1:
                row = equations[0]
                equations.append(row._replace(delta=(row.delta + 1) % modulus))
        rows = tuple(enumerate(equations))
        state, _ = verified(rows, modulus)
        exact = placeable_small(rows, modulus)
        assert not exact or state == "compatible"
        if cycle == 0:
            assert state == "compatible" and not exact
        fits += exact
        misses += state != "compatible"
        relaxed += state == "compatible" and not exact
    for pairs in (1, 2, 3):
        equations = tuple(enumerate(Equation(0, i, 0, 1, value) for i in range(1, pairs + 1) for value in (0, 1)))
        minimum, _ = deletion_test(equations, 2, modulus)
        assert minimum == (pairs if pairs < 3 else "rejected")
    return {"genuine_fits": fits, "rejected": misses, "relaxation_only": relaxed, "edit_controls": 3}


def shared_labels(registrations, rng):
    points = ordered_rows(registrations)
    labels = [[rng.randrange(model.MODULUS) for _ in range(n)] for n in model.LENGTHS]
    neighbors = defaultdict(list)
    for a, t, b, u in points:
        neighbors[a, t].append((b, u))
        neighbors[b, u].append((a, t))
    assigned = set()
    for cell in neighbors:
        if cell in assigned:
            continue
        symbol = rng.randrange(model.MODULUS)
        pending = [cell]
        assigned.add(cell)
        while pending:
            p, t = pending.pop()
            labels[p][t] = symbol
            for current in neighbors[p, t]:
                if current not in assigned:
                    assigned.add(current)
                    pending.append(current)
    assert all(labels[a][t] == labels[b][u] for a, t, b, u in points)
    return labels


def copy_plants(registrations, rng):
    points = ordered_rows(registrations)
    labels = shared_labels(registrations, rng)
    for steps in model.STEPS:
        for replicate in range(4):
            origins = {p: rng.randrange(len(steps)) for p in range(len(model.LENGTHS))}
            rotations = [rng.randrange(model.MODULUS) for _ in model.LENGTHS]
            chart = rng.sample(range(model.MODULUS), model.MODULUS)
            packet = []
            for panel, body in enumerate(labels):
                start = origins[panel]
                used_steps = steps[start:] + steps[:start]
                packet.append(tuple(chart[(p + offset + rotations[panel]) % model.MODULUS]
                                    for p, offset in zip(body, model.stepped(used_steps, len(body)))))
            actual_rows = phase_rows(points, packet, steps, origins)
            assert verified(actual_rows, model.MODULUS)[0] == "compatible"


def summarize_rows(registrations, packet, steps, robust):
    coordinates = ordered_rows(registrations)
    panels = panels_of(coordinates)
    stats, errors = Counter(), Counter()
    states, first_failure = 0, None
    for phases in product(range(len(steps)), repeat=len(panels)):
        rows = phase_rows(coordinates, packet, steps, dict(zip(panels, phases)))
        status, witness = verified(rows, model.MODULUS)
        stats[status] += 1
        if first_failure is None and witness:
            first_failure = {
                "phases": dict(zip((model.NAMES[p] for p in panels), phases)),
                "equations": [((model.NAMES[a], t, model.NAMES[b], u), rows[i][1])
                              for i in witness for (a, t, b, u) in (coordinates[i],)],
                "kind": status,
            }
    if robust and not stats["compatible"]:
        for phases in product(range(len(steps)), repeat=len(panels)):
            rows = phase_rows(coordinates, packet, steps, dict(zip(panels, phases)))
            grade, visited = deletion_test(rows, 2, model.MODULUS)
            errors[str(grade)] += 1
            states += visited
    return {
        "registrations": [name for name, _ in registrations],
        "panels": tuple(model.NAMES[i] for i in panels),
        "equations": len(coordinates),
        "starting_phase_status": dict(stats),
        "up_to_two_deletions": dict(errors),
        "deletion_states": states,
        "first_failure": first_failure,
    }


def main():
    utc = trial.utc()
    start = time.perf_counter()
    w129 = runpy.run_path(str(model.ROOT / "scripts/work/W129/phase.py"))
    registrations = w129["atlas_rows"]()
    components = component_rows(registrations)
    assert len(components) == 2
    rng = random.Random(SEED)
    controls = tiny_controls(rng)
    copy_plants(registrations, rng)
    packet, _, _ = model.read_eye()
    reports = []
    for steps in model.STEPS:
        singles = [summarize_rows([row], packet, steps, False) for row in registrations]
        joint = []
        for component in components:
            joint.append(summarize_rows(component, packet, steps, True))
            print(f"Copy controls completed {tuple(steps)} {joint[-1]['panels']}", flush=True)
        reports.append({"steps": steps, "singles": singles, "joint": joint})
    receipt = {
        "utc_start": utc,
        "utc_end": trial.utc(),
        "elapsed_seconds": time.perf_counter() - start,
        "atlas": model.pin(ATLAS),
        "seed": SEED,
        "tiny_controls": controls,
        "copy_plants": 8,
        "deletion_cap": BRANCH_CAP,
        "reports": reports,
    }
    print(json.dumps(model.write_json(model.RESULTS / "copy_constraints.json", receipt)))


if __name__ == "__main__":
    main()
