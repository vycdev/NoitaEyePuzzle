"""Exact signed path constraints on differences of injective chart coordinates."""

from collections import defaultdict
from itertools import combinations
from time import monotonic

from batch import grouped_choices
from inputs import IDS, Packet, input_csv, tiny_packets
from repair import Budget
from slope_stage import fitting_f5_slopes, literal_triangles
from slope_words import primitive
from w220 import save


def pair_constraints(packet, omitted):
    adjacent = defaultdict(list)
    for axis, passage in enumerate(IDS):
        arrows = sorted((x, y, j) for j, (m, x, y) in enumerate(packet.types)
                        if j not in omitted and m == passage)
        assert len({x for x, _, _ in arrows}) == len({y for _, y, _ in arrows}) == len(arrows)
        for (x, y, r), (z, w, s) in combinations(arrows, 2):
            a, b = (x, z), tuple(sorted((y, w)))
            flip = y > w
            adjacent[a].append((b, axis, 1, flip, r, s))
            adjacent[b].append((a, axis, -1, flip, r, s))

    routes, emitted = {}, {}
    modulus = packet.p - 1

    def audit_walk(initial, trail):
        coeffs, sign, vertex = [0] * 4, 0, initial
        for to, axis, direction, flip, r, s in trail:
            i, x, y = packet.types[r]
            j, z, w = packet.types[s]
            assert i == j == IDS[axis] and r not in omitted and s not in omitted
            assert (x, y) in packet.physical[i] and (z, w) in packet.physical[i]
            first, second = (x, z), (y, w)
            if direction < 0:
                first, second = second, first
            assert tuple(sorted(first)) == vertex and tuple(sorted(second)) == to
            assert flip == ((first[0] < first[1]) != (second[0] < second[1]))
            coeffs[axis] += direction
            sign ^= flip
            vertex = to
        return tuple(coeffs), sign, vertex

    def emit(root, first, second, relation, anchor, key):
        if key in emitted:
            return
        a, sign_a, end_a = audit_walk(root, first)
        b, sign_b, end_b = audit_walk(root, second)
        coeffs = tuple((x - y) % modulus for x, y in zip(a, b))
        if relation == "equal":
            assert end_a == end_b
        else:
            assert end_a != end_b and anchor in end_a and anchor in end_b
            sign_a ^= end_a[0] != anchor
            sign_b ^= end_b[0] != anchor
        value = (modulus // 2) * (sign_a ^ sign_b)
        assert key == (coeffs, value, relation)
        if any(coeffs) or (value == 0) != (relation == "equal"):
            emitted[key] = {"root": root, "walks": [first, second], "anchor": anchor}

    for root in sorted(adjacent):
        if root in routes:
            continue
        routes[root] = ((), (0, 0, 0, 0), 0)
        queue = [root]
        incident = defaultdict(list)
        for a in queue:
            path_a, coeffs, signal = routes[a]
            incident[a[0]].append(a)
            incident[a[1]].append(a)
            for arc in adjacent[a]:
                b, axis, move, flip, _, _ = arc
                updated = tuple(k + (move if i == axis else 0) for i, k in enumerate(coeffs))
                if b not in routes:
                    routes[b] = ((*path_a, arc), updated, signal ^ flip)
                    queue.append(b)
                    continue
                path_b, other, sign_b = routes[b]
                key = (tuple((u - v) % modulus for u, v in zip(updated, other)),
                       (modulus // 2) * (signal ^ flip ^ sign_b), "equal")
                if any(key[0]) or key[1]:
                    emit(root, (*path_a, arc), path_b, "equal", None, key)
        for anchor, pairs in incident.items():
            for a, b in combinations(pairs, 2):
                path_a, xa, s = routes[a]
                path_b, xb, t = routes[b]
                sign = s ^ t ^ (a[0] != anchor) ^ (b[0] != anchor)
                key = (tuple((u - v) % modulus for u, v in zip(xa, xb)),
                       (modulus // 2) * sign, "unequal")
                if any(key[0]) or key[1] == 0:
                    emit(root, path_a, path_b, "unequal", anchor, key)
    return emitted


def admitted_count(rules, budget):
    m = 82
    full = (1 << m) - 1
    constraints = set()
    for (a, h, b, d), value, sense in rules:
        reduced = ((a + h) % m, (b + h) % m, d)
        if not any(reduced):
            if (value == 0) != (sense == "equal"):
                return 0
            continue
        constraints.add((reduced, value, sense))
    if not constraints:
        return m ** 3
    cache = {}
    conditions = []
    for (a, b, d), v, sense in sorted(constraints, key=lambda x: (x[2], x)):
        if d not in cache:
            masks = [0] * m
            for z in range(m):
                masks[(d * z) % m] |= 1 << z
            cache[d] = masks
        conditions.append((a, b, v, cache[d], sense == "equal"))
    total = 0
    for x in range(m):
        budget.check()
        for y in range(m):
            survivors = full
            for a, b, v, masks, equal in conditions:
                selected = masks[(v - a * x - b * y) % m]
                survivors &= selected if equal else ~selected
                if not survivors:
                    break
            total += bin(survivors).count("1")
    return total


def main():
    budget = Budget(2)
    start = monotonic()
    _, powers = primitive(5)
    controls = 0
    for k, packet in enumerate(tiny_packets()):
        if k == 16:
            break
        rules = pair_constraints(packet, ())
        for slopes in fitting_f5_slopes(packet, set(range(len(packet.types)))):
            for coeffs, target, sense in rules:
                result = 1
                for a, b in zip(slopes, coeffs):
                    result = result * pow(a, b, 5) % 5
                assert (result == powers[target]) == (sense == "equal")
            controls += 1
        budget.check()
    raw, digest = input_csv()
    packet = Packet(83, raw)
    stats = []
    for pair in grouped_choices():
        try:
            budget.check()
            literal_triangles(packet, pair)
            rules = pair_constraints(packet, pair)
            count = admitted_count(rules, budget)
        except TimeoutError:
            break
        stats.append({"omitted": pair, "admitted": count, "rules": [
            {"signature": key[0], "value": key[1], "relation": key[2], **proof}
            for key, proof in sorted(rules.items())]})
    save("differences", {"csv_hash": digest, "F5_fitting_slopes": controls, "cases": stats,
                         "time_cpu_seconds": budget.used, "time_wall_seconds": monotonic() - start})
    print("Pair differences", [(row["omitted"], row["admitted"]) for row in stats], flush=True)


if __name__ == "__main__":
    main()
