"""Find a minimum deletion mask using counterexamples and a branch cover."""

import argparse
from collections import Counter
from functools import lru_cache
import json
import resource
from time import monotonic, process_time

from column_transport import GENERATED, Inventory, RESULTS, bind, bitmap, bits, incidence_receipt, local_signs, reconstruct, retained, save
from hitting_cover import ExhaustedBudget, HittingCover, cardinality, trim_cover, verify_cover
from mask_audit import verify_support


class CollisionOracle:
    def __init__(self, inventory, deadline):
        self.inventory = inventory
        self.deadline = deadline
        self.cached = lru_cache(maxsize=24_000)(inventory.subset)
        self.domains = {choice: bitmap(c for i in choice for c in bits(inventory.domains[i]))
                        for choice in inventory.subsets}

    def scan(self, deleted):
        found = []
        for choice in self.inventory.subsets:
            if process_time() >= self.deadline:
                raise ExhaustedBudget
            certificate = self.cached(choice, deleted & self.domains[choice])
            if certificate is None:
                continue
            support = bitmap(certificate['support'])
            for column in bits(support):
                if not support >> column & 1:
                    continue
                smaller = support ^ (1 << column)
                attempt = self.cached(choice, self.domains[choice] & ~smaller)
                if attempt:
                    certificate = attempt
                    support = bitmap(certificate['support'])
            integer = verify_support(self.inventory.maps, self.inventory.prime, certificate)
            assert not support & deleted
            found.append((support, certificate | {'integer': integer}))
        return found


def minimize_upper(oracle, upper):
    for column in reversed(tuple(bits(upper))):
        candidate = upper ^ (1 << column)
        if not oracle.scan(candidate):
            upper = candidate
    return upper


def solve_masks(inventory, deadline, checkpoint=None):
    oracle = CollisionOracle(inventory, deadline)
    proofs, log, lower = {}, [], 0
    upper, best_cover = inventory.domain, None
    visits = 0
    candidate = 0
    try:
        # A few fast upper candidates also generate constraints in different
        # regions before the exact master starts branching.
        for i in range(16):
            found = oracle.scan(candidate)
            if not found:
                upper = minimize_upper(oracle, candidate)
                break
            proofs.update(found)
            master = HittingCover(proofs, deadline)
            new_candidate = master.greedy(master.full)
            assert new_candidate != candidate
            candidate = new_candidate
        while lower < cardinality(upper):
            master = HittingCover(proofs, deadline)
            candidate, failure = master.solve(lower)
            visits += master.visits
            if failure is not None:
                assert candidate is None
                best_cover = (master, failure, lower)
                log.append({'lower': lower + 1, 'supports': len(master.supports), 'master_nodes': master.visits})
                lower += 1
                if checkpoint is not None:
                    checkpoint(lower, upper, [proofs[support] for support in master.supports])
                print('lower', lower, 'upper', cardinality(upper), 'after', len(proofs), 'supports', flush=True)
                continue
            assert candidate is not None and cardinality(candidate) <= lower
            found = oracle.scan(candidate)
            if not found:
                upper = candidate
                break
            assert all(support not in proofs for support, _ in found)
            proofs.update(found)
            log.append({'budget': lower, 'trial': tuple(bits(candidate)), 'new_supports': len(found)})
            if len(log) % 25 == 0:
                print('constraints', len(proofs), 'budget', lower, 'master visits', visits, flush=True)
    except ExhaustedBudget:
        pass
    if best_cover is None:
        proof_object = None
    else:
        master, failure, budget = best_cover
        support_proofs = [proofs[support] for support in master.supports]
        root, nodes = trim_cover(master.nodes, failure)
        proof_object = {'supports': support_proofs, 'budget': budget, 'root': root, 'nodes': nodes}
    return {'lower': lower, 'upper': tuple(bits(upper)), 'trace': log,
            'learned_supports': list(proofs.values()), 'cover': proof_object,
            'master_visits': visits, 'oracle_cache': oracle.cached.cache_info()._asdict()}


def target():
    began, wall = process_time(), monotonic()
    controls = json.loads((RESULTS / 'controls.json').read_text())
    physical, shape = reconstruct()
    assert controls['geometry'] == json.loads(json.dumps(incidence_receipt(shape)))
    maps = bind(shape, physical.rows)
    inv = Inventory(maps, 83)
    assert all(local_signs(retained(run, 0), 83)[0] == (True, False) for run in maps)
    baseline = inv.census(0)
    assert sum(map(bool, baseline)) == 25 and not any(baseline[:10])
    def checkpoint(internal_lower, upper, supports):
        # A later replay must still prove this budget. Persist its premises
        # before allocating memory for trimming the full branch cover.
        path = GENERATED / 'primary_checkpoint.json'
        interim = path.with_suffix('.tmp')
        save(interim, {'status': 'awaiting cover replay', 'budget': internal_lower - 1,
                      'upper': tuple(bits(upper)), 'supports': supports})
        interim.replace(path)

    report = solve_masks(inv, began + 3530, checkpoint)
    upper = bitmap(report['upper'])
    upper_census = inv.census(upper)
    assert not any(upper_census)
    counts = Counter(str(len(p['support'])) for p in report['learned_supports'])
    details = report.pop('learned_supports')
    proof_cover = report.pop('cover')
    trace = report.pop('trace')
    cover_size = 0
    if proof_cover:
        for p in proof_cover['supports']:
            assert verify_support(maps, 83, p) == p['integer']
        cover_size = verify_cover([p['support'] for p in proof_cover['supports']], proof_cover['nodes'],
                                  proof_cover['root'], proof_cover['budget'])
        assert report['lower'] == proof_cover['budget'] + 1
        path = RESULTS / 'lower_cover.json'
        if len(json.dumps(proof_cover, separators=(',', ':')).encode()) + 1 >= 2 ** 20:
            path = GENERATED / 'lower_cover.json'
        save(path, proof_cover)
    else:
        assert report['lower'] == 0
        path = None
    save(RESULTS / 'target.json', {**report, 'geometry': incidence_receipt(shape),
         'baseline': [{'runs': choice, 'forced_equalities': pairs} for choice, pairs in zip(inv.subsets, baseline)],
         'upper_signs': [local_signs(retained(run, upper), 83)[0] for run in maps],
         'upper_checks': len(upper_census), 'cover': str(path.relative_to(RESULTS.parents[2])) if path else None,
         'cover_nodes': cover_size, 'learned_support_sizes': counts,
         'learned_integer_supports': sum(p['integer'] for p in details),
         'trace_summary': {'steps': len(trace), 'exhausted_budgets': [event for event in trace if 'lower' in event]},
         'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print('interval', report['lower'], cardinality(upper), 'supports', len(details), 'cover', cover_size,
          'cpu', process_time() - began, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('target',))
    parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (3600, 3600))
    target()


if __name__ == '__main__':
    main()
