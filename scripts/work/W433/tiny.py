"""Enumerated maps and projection oracles on F3 and F5."""

from collections import Counter
from itertools import combinations, permutations, product

from model import maximum_matching, minimum_hall, pack, project, size, universe, values
from replay import check_inverse, check_matching, check_minimum_hall


def menus(p):
    full = universe(p)
    if p == 3:
        yield "all", product(range(full + 1), repeat=p)
        return

    def sparse():
        for k in range(3):
            for rows in combinations(range(p), k):
                for selected in product(range(full), repeat=k):
                    overrides = dict(zip(rows, selected))
                    yield tuple(overrides.get(d, full) for d in range(p))

    yield "at_most_two_restricted_rows", sparse()
    yield "singletons_and_unrestricted", product([*(1 << r for r in range(p)), full], repeat=p)
    for count in (2, 3):
        yield f"{count}_choices_each", product(
            [x for x in range(full + 1) if size(x) == count], repeat=p)


def oracle(p):
    maps = list(permutations(range(p)))
    legal = [perm for perm in maps if len({(d - u) % p for d, u in enumerate(perm)}) == p]

    def index(tables, subtract=False):
        result = [[0] * (1 << p) for _ in range(p)]
        for idx, perm in enumerate(tables):
            for d, v in enumerate(perm):
                u = (d - v) % p if subtract else v
                for mask in range(1 << p):
                    if mask & (1 << u):
                        result[d][mask] |= 1 << idx
        return result

    return [index(maps), index(maps, subtract=True), index(legal)], legal


def has_permutation(index, masks):
    available = index[0][masks[0]]
    for d, mask in enumerate(masks[1:], 1):
        available &= index[d][mask]
    return bool(available)


def census():
    results = []
    for p in (3, 5):
        oracles, legal = oracle(p)
        for inverse in legal:
            check_inverse({}, inverse, p)
        report = {"p": p, "legal_inverse_mappings": legal, "menus": {}}
        for name, cases in menus(p):
            counts = Counter()
            proofs = Counter()
            examples = {}
            max_nodes = 0
            for masks in cases:
                expected = tuple(has_permutation(index, masks) for index in oracles)
                domains = dict(enumerate(masks))
                actual = []
                witness = {}
                for subtract, name_i in enumerate(("u", "d_minus_u")):
                    graph = project(domains, p, subtract)
                    matched = maximum_matching(graph, p)
                    sets = {d: set(values(row)) for d, row in graph.items()}
                    check_matching(sets, matched)
                    passes = len(matched) == p
                    actual.append(passes)
                    if not passes:
                        proof = minimum_hall(graph, matched)
                        check_minimum_hall(sets, proof)
                        witness[name_i] = proof["rows"]
                        proofs[f"{name_i}_{len(proof['rows'])}"] += 1
                status, inverse, nodes = pack(domains, p)
                assert status in ("SAT", "UNSAT")
                max_nodes = max(max_nodes, nodes)
                if inverse is not None:
                    check_inverse(domains, inverse, p)
                assert (*actual, status == "SAT") == expected, (p, masks, expected, actual)
                key = "".join(str(int(x)) for x in expected)
                counts[key] += 1
                if all(masks):
                    examples.setdefault(key, {"domains": [list(values(row)) for row in masks],
                                              "hall_rows": witness})
            report["menus"][name] = {
                "counts_u_v_packing": dict(counts), "hall_witness_sizes": dict(proofs),
                "examples_with_no_empty_domains": examples, "max_pack_nodes": max_nodes,
            }
        results.append(report)
    assert any("110" in row["examples_with_no_empty_domains"]
               for result in results for row in result["menus"].values())
    return results
