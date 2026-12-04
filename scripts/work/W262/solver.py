"""Exact binary realization of parameterized period sets."""

import random
from time import process_time


class CpuLimit(Exception):
    pass


def check_limit(deadline):
    if process_time() >= deadline:
        raise CpuLimit


def period_components(length, periods):
    """Tie adjacent XORs whose equality is required by positive periods."""
    parent = list(range(length - 1))

    def root(index):
        while parent[index] != index:
            index = parent[index]
        return index

    for p in periods:
        for i in range(length - p - 1):
            left, right = sorted((root(i), root(i + p)))
            parent[right] = left
    return [root(i) for i in range(length - 1)]


def binary_word(components, ones):
    bits = ["0"]
    for component in components:
        bit = int(bool(ones & (1 << component)))
        bits.append(str(int(bits[-1]) ^ bit))
    return "".join(bits)


def differs(ones, edge):
    marked = ones & edge
    return marked != 0 and marked != edge


def solve(length, periods, deadline, probes=32):
    check_limit(deadline)
    components = period_components(length, periods)
    clauses = []
    for p in sorted(set(range(1, length)) - set(periods)):
        edges = set()
        for i in range(length - p - 1):
            left, right = components[i], components[i + p]
            if left != right:
                edges.add((1 << left) | (1 << right))
        if not edges:
            return {"status": "UNSAT", "proof": p, "nodes": 0, "probes": 0}
        clauses.append((p, tuple(sorted(edges))))
    clauses.sort(key=lambda item: (len(item[1]), item[0]))

    rng = random.Random((1 << length) | sum(1 << p for p in periods))
    for trial in range(probes):
        check_limit(deadline)
        ones = rng.getrandbits(length - 1)
        if all(any(differs(ones, edge) for edge in edges) for _, edges in clauses):
            return {"status": "SAT", "bits": binary_word(components, ones),
                    "nodes": 0, "probes": trial + 1}

    nodes = 0

    def split(known, ones):
        nonlocal nodes
        check_limit(deadline)
        nodes += 1
        smallest = None
        for period, edges in clauses:
            unassigned = 0
            remaining = 0
            for edge in edges:
                if edge & ~known:
                    unassigned |= edge & ~known
                    remaining += 1
                elif differs(ones, edge):
                    break
            else:
                if not unassigned:
                    return None, period
                if smallest is None or remaining < smallest[0]:
                    smallest = remaining, unassigned
        if smallest is None:
            return ones, None

        bit = smallest[1] & -smallest[1]
        left, left_proof = split(known | bit, ones)
        if left is not None:
            return left, None
        right, right_proof = split(known | bit, ones | bit)
        if right is not None:
            return right, None
        return None, [bit.bit_length() - 1, left_proof, right_proof]

    ones, proof = split(0, 0)
    if ones is None:
        return {"status": "UNSAT", "proof": proof, "nodes": nodes, "probes": probes}
    return {"status": "SAT", "bits": binary_word(components, ones),
            "nodes": nodes, "probes": probes}
