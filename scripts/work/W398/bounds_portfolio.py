"""Build packing lower bounds and check restricted repairs of an upper mask."""

from collections import Counter
import json
from itertools import combinations
from random import Random
import resource
from time import monotonic, process_time

from column_transport import Inventory, RESULTS, bitmap, bits, independent_inventory, save
from hitting_cover import ExhaustedBudget, HittingCover, cardinality, verify_cover
from mask_audit import independent_census, independent_signs, tiny_cases, verify_support
from mask_search import CollisionOracle, solve_masks


def verify_pack(maps, proofs, integer_only):
    seen = 0
    for certificate in proofs:
        integer = verify_support(maps, 83, certificate)
        assert not integer_only or integer
        columns = bitmap(certificate['support'])
        assert not columns & seen
        seen |= columns
    if proofs:
        assert verify_cover([p['support'] for p in proofs],
                            [['pack', list(range(len(proofs)))]], 0, len(proofs) - 1) == 1


def construct_packs(inv, anchors, deadline, seed):
    rng = Random(seed)
    oracle = CollisionOracle(inv, deadline)
    best = {False: [], True: []}
    attempts = 0
    try:
        while process_time() < deadline:
            integer_only = attempts % 3 == 2
            visits, picked, occupied = Counter(), [], 0
            while True:
                options = [(s, p) for s, p in oracle.scan(occupied) if not integer_only or p['integer']]
                if not options:
                    break
                mode = attempts % 5

                def priority(item):
                    mask, proof = item
                    cost = cardinality(mask & anchors)
                    size = cardinality(mask)
                    dependence = sum(visits[r] for r in proof['runs'])
                    return cost * 4 + size * (0.25 + 0.1 * mode) + dependence * 0.2 + rng.random() * mode

                mask, proof = min(options, key=priority)
                occupied |= mask
                picked.append(proof)
                for r in proof['runs']:
                    visits[r] += 1
                if len(picked) > len(best[integer_only]):
                    best[integer_only] = picked[:]
            attempts += 1
    except ExhaustedBudget:
        pass
    for use_integer, proofs in best.items():
        verify_pack(inv.maps, proofs, use_integer)
    return best, attempts


def repairs(inv, starting, deadline, arities=(1, 2)):
    oracle = CollisionOracle(inv, deadline)
    finished, upper = [], starting[0]
    for known in starting:
        options = [choice for arity in arities for choice in combinations(range(len(inv.maps)), arity)]
        options.sort(key=lambda seq: -sum(cardinality(known & inv.domains[i]) for i in seq))
        for choice in options:
            allowed = bitmap(c for i in choice for c in bits(inv.domains[i]))
            before = known & allowed
            if not before:
                continue
            outside = known & ~allowed
            supports = set()
            try:
                while True:
                    master = HittingCover(supports, deadline)
                    chosen, root = master.solve(cardinality(before) - 1)
                    if chosen is None:
                        assert verify_cover([list(bits(s)) for s in master.supports], master.nodes,
                                            root, cardinality(before) - 1)
                        finished.append({'runs': choice, 'cuts': len(supports), 'result': 'closed'})
                        break
                    candidate = outside | chosen
                    failures = oracle.scan(candidate)
                    if not failures:
                        assert not any(independent_census(inv.maps, 83, candidate)[1])
                        upper = candidate
                        finished.append({'runs': choice, 'cuts': len(supports), 'result': 'improved'})
                        return upper, finished
                    projected = {support & allowed for support, _ in failures}
                    assert all(s and s not in supports and not s & chosen for s in projected)
                    supports.update(projected)
            except ExhaustedBudget:
                return upper, finished
    return upper, finished


def qualify_brancher():
    controls = json.loads((RESULTS / 'controls.json').read_text())
    expected = {(row['prime'], row['name']): row['minimum'] for row in controls['tiny']}
    verified = 0
    for prime, name, maps in tiny_cases():
        if not all(independent_signs(span, prime)[0] for span in maps):
            continue
        inv = Inventory(maps, prime)
        result = solve_masks(inv, process_time() + 2)
        assert result['lower'] == len(result['upper']) == expected[prime, name]
        assert not any(independent_census(maps, prime, bitmap(result['upper']))[1])
        cover = result['cover']
        if cover:
            for certificate in cover['supports']:
                verify_support(maps, prime, certificate)
            assert verify_cover([p['support'] for p in cover['supports']], cover['nodes'],
                                cover['root'], cover['budget'])
        verified += 1
    return verified


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (35, 35))
    began, wall = process_time(), monotonic()
    qualified = qualify_brancher()
    _, _, maps = independent_inventory()
    inv = Inventory(maps, 83)
    cut = json.loads((RESULTS / 'reflection_cut.json').read_text())
    anchors = bitmap(c for row in cut['run_cuts'] for c in row['mask'])
    assert all(not (inv.domains[i] & inv.domains[j]) for i, j in combinations(range(len(maps)), 2))
    packs, attempts = construct_packs(inv, anchors, began + 23, 398202612)
    packing_ceiling = cardinality(anchors) // 2
    assert all(len(options) <= packing_ceiling for options in packs.values())
    seeds = [bitmap(row['mask']) for row in cut['winners']]
    upper, finished = repairs(inv, seeds, began + 33)
    save(RESULTS / 'bounds_portfolio.json', {'qualified_tiny_optima': qualified, 'attempts': attempts,
         'field_pack': packs[False], 'integer_pack': packs[True], 'packing_ceiling': packing_ceiling,
         'anchor_cut_columns': cardinality(anchors), 'upper': tuple(bits(upper)), 'restricted_trials': finished,
         'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print('packs', len(packs[False]), len(packs[True]), 'upper', cardinality(upper),
          'repairs checked', len(finished), 'CPU seconds', process_time() - began, flush=True)


if __name__ == '__main__':
    main()
