"""Signed coordinate obstructions for translations in arbitrary abelian groups."""

from collections import Counter, deque
from itertools import combinations, product
from math import gcd
import json
import random
import resource
from time import monotonic, process_time

from algebra import Arrow, collision_groups, pair_count
from inputs import GLYPHS, RESULTS, configurations, eyes, retained_ids, save


def add_multiple(dst, src, coefficient):
    if coefficient:
        for index, value in src.items():
            total = dst.get(index, 0) + coefficient * value
            if total:
                dst[index] = total
            else:
                dst.pop(index, None)


class MaskLattice:
    """Incremental integral elimination with unimodular Euclidean row updates."""

    def __init__(self):
        self.pivots = {}

    def add(self, vector, proof):
        while any(vector):
            column = next(i for i, value in enumerate(vector) if value)
            if column not in self.pivots:
                if vector[column] < 0:
                    vector = [-v for v in vector]
                    proof = {i: -v for i, v in proof.items()}
                self.pivots[column] = vector, proof
                return

            previous, prior_proof = self.pivots[column]
            quotient = vector[column] // previous[column]
            vector = [a - quotient * b for a, b in zip(vector, previous)]
            add_multiple(proof, prior_proof, -quotient)
            if vector[column]:
                self.pivots[column] = vector, proof
                vector, proof = previous, prior_proof

    def reduce(self, original):
        form, proof = original.copy(), {}
        for column, (row, expansion) in sorted(self.pivots.items()):
            quotient = form[column] // row[column]
            if quotient:
                form = [a - quotient * b for a, b in zip(form, row)]
                add_multiple(proof, expansion, quotient)
        return tuple(form), proof


def graph_lattice(arrows, glyph_count, row_count, ids):
    graph = [[] for _ in range(glyph_count)]
    for index in ids:
        mask, _, a, b = arrows[index]
        graph[a].append((b, mask, index, 1))
        graph[b].append((a, mask, index, -1))

    root = [None] * glyph_count
    potentials = [None] * glyph_count
    path = [None] * glyph_count
    num_components = 0
    for start in range(glyph_count):
        if root[start] is not None:
            continue
        num_components += 1
        root[start], potentials[start], path[start] = start, [0] * row_count, {}
        pending = deque([start])
        while pending:
            a = pending.popleft()
            for b, mask, index, sign in graph[a]:
                if root[b] is None:
                    root[b] = start
                    potentials[b] = potentials[a].copy()
                    potentials[b][mask] += sign
                    path[b] = path[a].copy()
                    path[b][index] = sign
                    pending.append(b)

    lattice = MaskLattice()
    for index in ids:
        mask, _, a, b = arrows[index]
        chord = [v - u for u, v in zip(potentials[a], potentials[b])]
        chord[mask] -= 1
        proof = {index: 1}
        add_multiple(proof, path[a], 1)
        add_multiple(proof, path[b], -1)
        lattice.add(chord, proof)

    keys, expressions = [], []
    for r, weight, lead in zip(root, potentials, path):
        remainder, proof = lattice.reduce(weight)
        keys.append((r, remainder))
        add_multiple(proof, lead, 1)
        expressions.append(proof)
    rank = glyph_count - num_components + len(lattice.pivots)
    return rank, collision_groups(keys), expressions


def direct_lattice(arrows, glyph_count, row_count, ids):
    """Batch reduce the full integer incidence matrix without graph information."""
    width = row_count + glyph_count
    pending = []
    for index in ids:
        m, _, a, b = arrows[index]
        equation = [0] * width
        equation[m] = -1
        equation[row_count + a] -= 1
        equation[row_count + b] += 1
        pending.append(equation)

    pivots = []
    for column in range(width):
        while True:
            nonzero = [i for i, row in enumerate(pending) if row[column]]
            if not nonzero:
                break
            choice = min(nonzero, key=lambda i: abs(pending[i][column]))
            pivot = pending.pop(choice)
            if pivot[column] < 0:
                pivot = [-x for x in pivot]
            divides = True
            for i, row in enumerate(pending):
                quotient, remainder = divmod(row[column], pivot[column])
                divides &= remainder == 0
                if quotient:
                    pending[i] = [a - quotient * b for a, b in zip(row, pivot)]
            if divides:
                pivots.append((column, pivot))
                break
            pending.append(pivot)
        pending = [row for row in pending if any(row)]

    coords = []
    for glyph in range(glyph_count):
        form = [0] * width
        form[glyph + row_count] = 1
        for column, pivot in pivots:
            quotient = form[column] // pivot[column]
            if quotient:
                form = [a - quotient * b for a, b in zip(form, pivot)]
        coords.append(tuple(form))
    return len(pivots), collision_groups(coords)


def signed_witness(arrows, retained, proof, first, last):
    assert set(proof) <= retained and all(proof.values())
    glyphs = Counter()
    masks = Counter()
    for index, multiplier in proof.items():
        row, _, left, right = arrows[index]
        glyphs[left] -= multiplier
        glyphs[right] += multiplier
        masks[row] -= multiplier
    assert {g: value for g, value in glyphs.items() if value} == {first: -1, last: 1}
    assert not any(masks.values())


def differences(expressions, first, last):
    proof = expressions[last].copy()
    add_multiple(proof, expressions[first], -1)
    return proof


def verified(arrows, physical, glyphs, rows, ids):
    rank, classes, expressions = graph_lattice(arrows, glyphs, rows, ids)
    assert (rank, classes) == direct_lattice(physical, glyphs, rows, ids[::-1])
    retained = set(ids)
    for group in classes:
        for first, last in combinations(group, 2):
            signed_witness(physical, retained, differences(expressions, first, last), first, last)
    return rank, classes, expressions


def validate_group(arrows, chart, masks, moduli, injective):
    if injective:
        assert len(chart) == len(set(chart))
    for row, _, x, y in arrows:
        result = tuple((a + b) % p for a, b, p in zip(chart[x], masks[row], moduli))
        assert chart[y] == result


def qualification():
    counts = Counter()
    for first, second in product(range(1, 8), repeat=2):
        period = gcd(first, second)
        glyph_count = first + second + 9
        arrows = [
            Arrow(0, i, start + i, start + (i + 1) % length)
            for start, length in ((0, first), (first, second))
            for i in range(length)
        ]
        arrows.extend(Arrow(0, i, first + second + i, first + second + i + 1) for i in range(8))
        chart = [(comp, i % period) for comp, length in enumerate((first, second, 9))
                 for i in range(length)]
        validate_group(arrows, chart, [(0, 1 % period)], (3, period), injective=False)
        _, groups, _ = verified(arrows, arrows, glyph_count, 1, list(range(len(arrows))))
        assert groups == collision_groups(chart)
        counts["gcd_packets"] += 1
        counts["gcd_signed_pairs"] += pair_count(groups)

    rng = random.Random(2026120429604)
    for _ in range(24):
        p, q = (rng.randrange(3, 10) for _ in range(2))
        chart = list(product(range(p), range(q)))
        rng.shuffle(chart)
        labels = {coord: label for label, coord in enumerate(chart)}
        masks = [(1, 0), (0, 1), (1, 1)]
        arrows = [
            Arrow(r, x, x, labels[(u + du) % p, (v + dv) % q])
            for r, (du, dv) in enumerate(masks[:2]) for x, (u, v) in enumerate(chart)
        ]
        selected = rng.sample(range(len(chart)), 2)
        for offset, x in enumerate(selected):
            u, v = chart[x]
            arrows.append(Arrow(2, offset, x, labels[(u + 1) % p, (v + 1) % q]))
        ids = list(range(len(arrows)))
        validate_group(arrows, chart, masks, (p, q), injective=True)
        _, groups, _ = verified(arrows, arrows, len(chart), 3, ids)
        assert not groups
        preserved, corrupt = arrows[-2:]
        wrong = rng.choice(sorted(set(range(len(chart))) - {preserved.target, corrupt.target}))
        arrows[-1] = Arrow(corrupt.row, corrupt.offset, corrupt.source, wrong)
        _, groups, _ = verified(arrows, arrows, len(chart), 3, ids)
        assert any({wrong, corrupt.target} <= set(group) for group in groups)
        counts["mixed_group_pairs"] += 1
        counts["mixed_group_cells_per_version"] += len(arrows)
        counts["mutated_signed_pairs"] += pair_count(groups)
    return dict(counts)



def forward_squares(physical, ids):
    maps = {}
    for i in ids:
        a = physical[i]
        entry = maps.setdefault(a.row, {})
        entry.setdefault(a.source, (a.target, i))
        assert entry[a.source][0] == a.target
    defined = failed = 0
    retained = set(ids)
    for left, right in combinations(maps.values(), 2):
        for start in left.keys() & right.keys():
            b, edge_b = left[start]
            c, edge_c = right[start]
            if b not in right or c not in left:
                continue
            left_then_right, edge_br = right[b]
            right_then_left, edge_cl = left[c]
            defined += 1
            if left_then_right != right_then_left:
                proof = {}
                for index, direction in ((edge_b, 1), (edge_br, 1), (edge_c, -1), (edge_cl, -1)):
                    add_multiple(proof, {index: 1}, direction)
                signed_witness(physical, retained, proof, right_then_left, left_then_right)
                failed += 1
    return {"defined": defined, "failed": failed}


def smallest_witness(groups, expressions):
    options = [
        (group[0], later, differences(expressions, group[0], later))
        for group in groups for later in group[1:]
    ]
    first, last, proof = min(options, key=lambda x: (len(x[2]), x[0], x[1]))
    return {"glyphs": [first, last], "signed_incidences": sorted(proof.items())}


def smaller_supports(passages, primary, physical):
    report = {}
    for trim in (0, 4):
        trimmed = retained_ids(primary, passages, trim, -1)
        cases = []
        for width in (1, 2):
            for rows in combinations(range(len(passages)), width):
                ids = [i for i in trimmed if primary[i].row in rows]
                _, groups, expressions = verified(primary, physical, GLYPHS, len(passages), ids)
                squares = forward_squares(physical, ids)
                assert not squares["failed"] or groups
                case = {"rows": [passages[row].name for row in rows], "forced_pairs": pair_count(groups),
                        "forward_squares": squares}
                if groups and not squares["failed"]:
                    case["signed_witness"] = smallest_witness(groups, expressions)
                cases.append(case)
        report[trim] = cases
    assert sum(map(len, report.values())) == 342
    return report


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 301))
    wall, cpu = monotonic(), process_time()
    baseline = json.loads((RESULTS / "eye.json").read_text())["branches"]
    assert any(branch["xor"]["forced_pairs"] and branch["z83"]["forced_pairs"] for branch in baseline)
    controls = qualification()
    passages, primary, physical, _ = eyes()
    branches = []
    replayed_pairs = 0
    for (trim, omitted, ids), previous in zip(configurations(primary, passages), baseline):
        omit_name = None if omitted == -1 else passages[omitted].name
        assert (trim, omit_name, len(ids)) == (
            previous["trim_from_each_end"], previous["omitted_row"], previous["incidences_retained"]
        )
        rank, groups, expressions = verified(primary, physical, GLYPHS, len(passages), ids)
        covered = {
            field: [set(group["glyphs"] if field == "xor" else group) for group in previous[field]["classes"]]
            for field in ("xor", "z83")
        }
        assert all(any(set(group) <= g for g in covered[field])
                   for field in covered for group in groups)
        replayed_pairs += pair_count(groups)
        squares = forward_squares(physical, ids)
        assert not squares["failed"] or groups
        branches.append({
            "trim_from_each_end": trim, "omitted_row": omit_name,
            "rational_rank": rank, "forced_pairs": pair_count(groups), "forward_squares": squares,
            "classes": [{"glyphs": group, "anchor_to_each_later_glyph": [
                sorted(differences(expressions, group[0], later).items()) for later in group[1:]
            ]} for group in groups],
        })
    supports = smaller_supports(passages, primary, physical)
    result = {
        "qualification": controls, "eye": branches, "replayed_pairs": replayed_pairs,
        "smaller_supports": supports,
        "time": {"seconds": monotonic() - wall, "cpu_seconds": process_time() - cpu},
    }
    save("abelian.json", result)
    print(controls, replayed_pairs, result["time"])


if __name__ == "__main__":
    main()
