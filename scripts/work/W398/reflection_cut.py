"""Find a checked upper witness by selectively restoring reflection signs."""

from itertools import combinations
from random import Random
import resource
from time import monotonic, process_time

from column_transport import Inventory, RESULTS, bind, bitmap, bits, independent_inventory, save
from hitting_cover import HittingCover, cardinality, verify_cover
from mask_audit import independent_census, independent_signs, powerset, tiny_cases
from run import SEED, paired_plant


def bad_pair(a, b):
    e, f = (a.source, a.target), (b.source, b.target)
    if e == f:
        return False
    imposed = {e, f, e[::-1], f[::-1]}
    return (len({x for x, _ in imposed}) < len(imposed)
            or (e[0] == e[1] and f[0] == f[1]))


def cuts(run, deadline):
    obstructions = [bitmap((a.id, b.id)) for a, b in combinations(run, 2) if bad_pair(a, b)]
    master = HittingCover(obstructions, deadline)
    proof = 0
    for budget in range(len(run) + 1):
        chosen, root = master.solve(budget)
        if chosen is not None:
            assert cardinality(chosen) == budget
            return chosen, len(master.supports), proof
        proof = verify_cover([list(bits(s)) for s in master.supports], master.nodes, root, budget)
    raise AssertionError('Deleting every column must admit reflection')


def target():
    began, wall = process_time(), monotonic()
    model, shape, maps = independent_inventory()
    inventory = Inventory(maps, 83)
    assert sum(map(cardinality, inventory.domains)) == cardinality(inventory.domain)
    _, complete = independent_census(maps, 83, 0)
    pair_conflicts = tuple(choice for choice, pairs in zip(inventory.subsets, complete) if pairs)
    assert all(len(choice) == 2 for choice in pair_conflicts)
    solutions = [cuts(span, began + 60) for span in maps]
    for (chosen, _, _), columns in zip(solutions, maps):
        assert independent_signs([cell for cell in columns if not chosen >> cell.id & 1], 83) == (True, True)
    best_cost, winners = len(shape[1]), []
    for run_choice in powerset((1 << len(maps)) - 1):
        if any(not (run_choice >> a & 1 or run_choice >> b & 1) for a, b in pair_conflicts):
            continue
        selected = sum(solutions[r][0] for r in bits(run_choice))
        cost = cardinality(selected)
        if cost < best_cost:
            best_cost, winners = cost, []
        if cost == best_cost:
            winners.append((run_choice, selected))
    for _, selected in winners:
        _, checks = independent_census(maps, 83, selected)
        assert not any(checks)
    sparse = sparse_controls(model.words, shape)
    return {'menu_size': len(inventory.subsets), 'run_subsets': 1 << len(maps), 'pair_conflicts': pair_conflicts,
            'run_cuts': [{'run': i, 'mask': tuple(bits(chosen)), 'obstructions': obstructions,
                          'minimality_cover_nodes': nodes} for i, (chosen, obstructions, nodes) in enumerate(solutions)],
            'minimum': best_cost, 'winners': [{'runs': tuple(bits(run_choice)), 'mask': tuple(bits(selected))}
                                               for run_choice, selected in winners],
            'dihedral_controls': sparse, 'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall}


def controls():
    comparisons = 0
    for prime, _, maps in tiny_cases():
        for run in maps:
            domain = bitmap(cell.id for cell in run)
            expected = min(cardinality(mask) for mask in powerset(domain)
                           if independent_signs([cell for cell in run if not mask >> cell.id & 1], prime)[1])
            actual, _, _ = cuts(run, process_time() + 10)
            assert cardinality(actual) == expected
            comparisons += 1
    return comparisons


def sparse_controls(words, shape):
    actions = tuple(dict.fromkeys(action for word in words for action in word))
    rng = Random(SEED)
    accepted = []
    for _ in range(64):
        trial = paired_plant(words, actions, rng)
        if trial is None:
            continue
        rows, _, _ = trial
        maps = bind(shape, rows)
        budget = process_time() + 10
        options = [cuts(span, budget)[0] for span in maps]
        selected = bitmap(c for mask in options for c in bits(mask))
        signs, checks = independent_census(maps, 83, selected)
        assert all(sign[1] for sign in signs) and not any(checks)
        accepted.append(list(map(cardinality, options)))
        if len(accepted) == 8:
            return accepted
    raise AssertionError('Eight legal incidence controls were required')


if __name__ == '__main__':
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    start = process_time()
    checked = controls()
    result = target()
    result.update(tiny_run_controls=checked, total_cpu_seconds=process_time() - start)
    save(RESULTS / 'reflection_cut.json', result)
    print('reflection-cut upper bound', result['minimum'], 'optimal run choices', len(result['winners']),
          'CPU seconds', result['total_cpu_seconds'], flush=True)
