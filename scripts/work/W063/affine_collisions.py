"""Screen for equal chart coordinates forced by local affine edge equations."""

import itertools
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import replay
from affine_cycles import audit_group, cell_constraints, primitive_logs, word_tables
from localize import ORDER, RECEIPTS, shape_shuffle
from run import PASSAGES, assess, positive_controls, w005


TINY_SEED = 20261203663
PLANT_SEED = 20261203763
NULL_SEED = 20261203863
LIMIT_SECONDS = 480


@dataclass(frozen=True)
class ConnectedEquations:
    labels: tuple
    colors: tuple
    tree: tuple
    edges: tuple
    chords: tuple


def connected_equations(order, packet, zero, mode):
    adjacency = [[] for _ in range(order)]
    for group, arrow in enumerate(packet):
        for x, y in arrow:
            if x == zero:
                assert y == zero
                continue
            assert y != zero
            record = x, y, group
            adjacency[x].append((y, record))
            if x != y:
                adjacency[y].append((x, record))
    colors = {zero: 0}
    components = []
    for root in range(order):
        if root in colors or not adjacency[root]:
            continue
        todo = deque([root])
        colors[root] = 0
        labels, tree, edges = [], [], set()
        while todo:
            parent = todo.popleft()
            labels.append(parent)
            for child, edge in adjacency[parent]:
                x, _, group = edge
                edges.add(edge)
                required = colors[parent] ^ mode[group]
                if child in colors:
                    assert colors[child] == required
                    continue
                colors[child] = required
                todo.append(child)
                tree.append((parent, child, edge))
        translated = tuple((x, y, group, 2 * group + colors[x]) for x, y, group in sorted(edges))
        tree_edges = {edge for _, _, edge in tree}
        components.append(ConnectedEquations(
            tuple(labels), tuple(colors[x] for x in labels),
            tuple((parent, child, group, 2 * group + colors[x], parent == x)
                  for parent, child, (x, _, group) in tree),
            translated, tuple(edge for edge in translated if edge[:3] not in tree_edges),
        ))
    return tuple(components)


class RowSpan:
    def __init__(self, prime):
        self.prime = prime
        self.basis = {}

    def normal_form(self, expression):
        residual = list(expression)
        for i in sorted(self.basis):
            if residual[i]:
                row = self.basis[i]
                weight = residual[i]
                for j in range(i, len(residual)):
                    residual[j] = (residual[j] - weight * row[j]) % self.prime
        return tuple(residual)

    def insert(self, expression):
        residual = self.normal_form(expression)
        lead = next((i for i, n in enumerate(residual) if n), None)
        if lead is not None:
            scale = pow(residual[lead], -1, self.prime)
            self.basis[lead] = tuple(value * scale % self.prime for value in residual)


def path_equalities(component, slopes, prime, first_only=False):
    width = 1 + 2 * len(slopes)
    inverse = tuple(pow(slope, -1, prime) for slope in slopes)
    expressions = {component.labels[0]: [1] + [0] * (width - 1)}
    for parent, child, group, shift, forward in component.tree:
        factor = slopes[group] if forward else inverse[group]
        result = [value * factor % prime for value in expressions[parent]]
        result[1 + shift] = (result[1 + shift] + (1 if forward else -factor)) % prime
        expressions[child] = result
    span = RowSpan(prime)
    for x, y, group, shift in component.chords:
        equation = [(b - slopes[group] * a) % prime for a, b in zip(expressions[x], expressions[y])]
        equation[1 + shift] = (equation[1 + shift] - 1) % prime
        span.insert(equation)
    groups = defaultdict(list)
    for label, color in zip(component.labels, component.colors):
        key = color, span.normal_form(expressions[label])
        previous = groups[key]
        if first_only and previous:
            return (tuple(sorted((label, previous[0]))),)
        previous.append(label)
    return tuple(sorted(pair for group in groups.values()
                        for pair in itertools.combinations(sorted(group), 2)))


def full_equation_equalities(component, slopes, prime):
    """Direct Gauss-Jordan on glyph and shift variables; compare free coefficients."""
    labels = component.labels
    index = {x: i for i, x in enumerate(labels)}
    width = len(labels) + 2 * len(slopes)
    matrix = []
    for x, y, group, shift in component.edges:
        row = [0] * width
        row[index[x]] = -slopes[group]
        row[index[y]] += 1
        row[len(labels) + shift] = -1
        matrix.append([value % prime for value in row])
    pivots = {}
    next_row = 0
    for col in range(width):
        row = next((i for i in range(next_row, len(matrix)) if matrix[i][col]), None)
        if row is None:
            continue
        normalizer = pow(matrix[row][col], -1, prime)
        pivot = [value * normalizer % prime for value in matrix[row]]
        matrix[row], matrix[next_row] = matrix[next_row], pivot
        for i in range(len(matrix)):
            if i != next_row and matrix[i][col]:
                factor = matrix[i][col]
                matrix[i] = [(old - factor * active) % prime for old, active in zip(matrix[i], pivot)]
        pivots[col] = next_row
        next_row += 1
    free = tuple(j for j in range(width) if j not in pivots)
    groups = defaultdict(list)
    for col, (label, color) in enumerate(zip(labels, component.colors)):
        if col in pivots:
            signature = tuple(-matrix[pivots[col]][j] % prime for j in free)
        else:
            signature = tuple(int(col == j) for j in free)
        groups[color, signature].append(label)
    return tuple(sorted(pair for group in groups.values()
                        for pair in itertools.combinations(sorted(group), 2)))


def brute_equalities(component, slopes, prime):
    """Synthetic oracle. Derive every permissible coordinate vector from first principles."""
    labels = component.labels
    possible = []
    for coordinates in itertools.product(range(prime), repeat=len(labels)):
        known = dict(zip(labels, coordinates))
        shifts = {}
        for x, y, group, shift in component.edges:
            value = (known[y] - slopes[group] * known[x]) % prime
            if shifts.setdefault(shift, value) != value:
                break
        else:
            possible.append(coordinates)
    assert possible
    return tuple(sorted(
        tuple(sorted((labels[i], labels[j])))
        for i, j in itertools.combinations(range(len(labels)), 2)
        if component.colors[i] == component.colors[j] and all(c[i] == c[j] for c in possible)
    ))


def tiny_controls():
    rng = random.Random(TINY_SEED)
    checks = Counter()
    for _ in range(256):
        zero, *labels = rng.sample(range(7), 7)
        blocks_ = labels[:3], labels[3:]
        packet, mode, slopes = [], [], []
        for _ in range(2):
            bit = rng.randrange(2)
            full = {zero: zero}
            for side, block in enumerate(blocks_):
                target = blocks_[side ^ bit]
                full.update(zip(block, rng.sample(target, 3)))
            support = rng.sample(range(7), rng.randrange(8))
            packet.append(tuple((x, full[x]) for x in support))
            mode.append(bit)
            slopes.append(rng.randint(1, 2))
        for component in connected_equations(7, packet, zero, mode):
            reduced = path_equalities(component, slopes, 3)
            direct = full_equation_equalities(component, slopes, 3)
            brute = brute_equalities(component, slopes, 3)
            assert reduced == direct == brute
            checks["components"] += 1
            checks["components_with_collision"] += bool(brute)
    fixed_and_moved = (((1, 1), (2, 3)), ((1, 2),))
    component, = connected_equations(ORDER, fixed_and_moved, 0, (0, 0))
    assert (2, 3) in path_equalities(component, (1, 1), 41)
    assert path_equalities(component, (1, 1), 41) == full_equation_equalities(component, (1, 1), 41)
    return dict(checks)


def log_candidates(size, constraints):
    if any(not mask for _, mask in constraints):
        return
    for assignment in itertools.product(range(40), repeat=size):
        if all((mask >> (sum(a * e for a, e in zip(assignment, powers)) % 40)) & 1
               for powers, mask in constraints):
            yield assignment


def product_candidates(size, constraints, powers):
    if any(not mask for _, mask in constraints):
        return
    laws = []
    for coefficients, mask in constraints:
        allowed = {n for i, n in enumerate(powers) if (mask >> i) & 1}
        laws.append((tuple({n: pow(n, e, 41) for n in powers} for e in coefficients), allowed))
    for assignment in itertools.product(powers, repeat=size):
        if all(math.prod(column[n] for n, column in zip(assignment, law)) % 41 in allowed
               for law, allowed in laws):
            yield assignment


@lru_cache(maxsize=16384)
def fast_collision(components, slopes):
    for component in components:
        pairs = path_equalities(component, slopes, 41, first_only=True)
        if pairs:
            return component, pairs[0]
    return None


def audit_sample(components, slopes, observed):
    # Do not stop at the same component as the path-based solver.
    found = {c: full_equation_equalities(c, slopes, 41) for c in reversed(components)}
    assert bool(observed) == any(found.values())
    if observed:
        component, pair = observed
        assert pair in found[component]


def audit_exhaustion(components, constraints, powers, size, seen, expiry, full_replay):
    count = 0
    for count, values in enumerate(product_candidates(size, constraints, powers), 1):
        if time.perf_counter() >= expiry:
            return False
        assert values in seen
        collision = fast_collision(components, values)
        assert collision
        if full_replay:
            component, pair = collision
            assert pair in full_equation_equalities(component, values, 41)
    assert count == len(seen)
    return True


def screen(catalog, powers, packet, planted=None, strength_audit=False, binary_only=False):
    began = time.perf_counter()
    expiry = began + LIMIT_SECONDS
    cells, _, _ = assess(ORDER, packet)
    keys = [key for key, (_, count) in cells.items() if count]
    assert not planted or planted[:2] in keys
    if planted:
        keys = [planted[:2]]
    tables = tuple(word_tables(packet)) if keys else ()
    cache = {}
    completed = {}
    res = []
    for zero, mode in keys:
        components = connected_equations(ORDER, packet, zero, mode)
        constraints = cell_constraints(catalog, tables, zero, mode, cache)
        signature = components, constraints
        if planted:
            known = planted[2]
            exponents = tuple(powers.index(slope) for slope in known)
            assert all((mask >> (sum(a * e for a, e in zip(exponents, coefficients)) % 40)) & 1
                       for coefficients, mask in constraints)
            assert fast_collision(components, known) is None
            audit_sample(components, known, None)
            res.append({"zero": zero, "mode": mode, "status": "retained", "tested": 1})
            break
        if signature in completed:
            res.append({"zero": zero, "mode": mode, **completed[signature]})
            continue
        tried = set()
        status = "rejected"
        sample = None
        for exponents in log_candidates(len(packet), constraints):
            if time.perf_counter() >= expiry:
                status = "unknown"
                break
            slopes = tuple(powers[e] for e in exponents)
            tried.add(slopes)
            collision = fast_collision(components, slopes)
            if collision is None:
                if strength_audit:
                    audit_sample(components, slopes, None)
                status = "retained"
                break
            if sample is None:
                if strength_audit:
                    audit_sample(components, slopes, collision)
                sample = {"slopes": slopes, "forced_pair": collision[1]}
        if status == "rejected":
            audit = audit_exhaustion(components, constraints, powers, len(packet), tried, expiry, strength_audit)
            if not audit or time.perf_counter() >= expiry:
                status = "unknown"
        completed[signature] = {"status": status, "tested": len(tried),
                                "first_verified_collision" if strength_audit else "first_collision": sample}
        res.append({"zero": zero, "mode": mode, **completed[signature]})
        if binary_only and status == "retained":
            break
    return {"cells": res, "counts": dict(Counter(row["status"] for row in res)),
            "runtime_seconds": time.perf_counter() - began}


def main():
    started = time.perf_counter()
    checks = tiny_controls()
    primary = json.loads((RECEIPTS / "block_invariant.json").read_text())
    local = json.loads((RECEIPTS / "localize.json").read_text())
    packet, _, _ = replay.extract(primary["input"]["chart_in_rank_order"])
    keys, images, _ = w005.census()
    catalog, _ = audit_group(keys, images)
    _, _, powers = primitive_logs(41)
    supports = [tuple(sorted(x for x, _ in arrow)) for arrow in packet]
    plants = positive_controls(supports, keys, images, seed=PLANT_SEED)
    rng = random.Random(NULL_SEED)
    subsets = []
    for row in local["subsets"]:
        if not row["maximal_compatible"]:
            continue
        passages = row["passages"]
        indices = tuple(PASSAGES.index(p) for p in passages)
        subset = tuple(packet[i] for i in indices)
        plant_counts = []
        for plant in plants:
            planted_mode = tuple(plant["planted_mode"][i] for i in indices)
            planted_slopes = tuple(math.prod(n for n, _ in plant["factors"][i]) % 41 for i in indices)
            planted = plant["planted_zero"], planted_mode, planted_slopes
            assessment = screen(catalog, powers, tuple(plant["arrows"][i] for i in indices), planted)
            plant_counts.append(assessment["counts"])
        print(json.dumps({"passages": passages, "known_controls": len(plant_counts)}), flush=True)
        null_counts = [screen(catalog, powers, shape_shuffle(subset, rng), binary_only=True)["counts"]
                       for _ in range(32)]
        print(json.dumps({"passages": passages, "shape_controls": len(null_counts)}), flush=True)
        eye = screen(catalog, powers, subset, strength_audit=True)
        subsets.append({"passages": passages, "plant_counts": plant_counts,
                        "null_counts": null_counts, "eye": eye})
        print(json.dumps({"passages": passages, "eye_cells": eye["counts"]}), flush=True)
    output = {"tiny_checks": checks, "synthetic_packets": 256, "seeds": [TINY_SEED, PLANT_SEED, NULL_SEED],
              "cap_seconds_per_screen": LIMIT_SECONDS, "subsets": subsets,
              "seconds": time.perf_counter() - started}
    destination = Path(sys.argv[1]) if len(sys.argv) > 1 else RECEIPTS / "affine_collisions.json"
    destination.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({"tiny": checks, "seconds": output["seconds"],
                      "eye": [(r["passages"], r["eye"]["counts"]) for r in subsets]}))


if __name__ == "__main__":
    main()
