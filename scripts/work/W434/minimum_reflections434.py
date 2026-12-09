"""Bound reflected actions and audit retained reads of the two-chart witnesses."""

import argparse
from collections import Counter, deque
from time import monotonic

from native_two434 import BINARY, Projected, SOURCE, total_cpu
from reflected434 import Reflected, erase, independent_inventory, reconstruct, reset_sign
from replay434 import LiteralTrace
from run434 import PRIME, RESULTS, digest, load, registered, save
from two_charts434 import SEED, Tagged, check_decks, representatives, unpacked


def shortest_words(columns, space):
    generators = {}
    for action, syndrome in columns.items():
        if syndrome:
            generators.setdefault(syndrome, action)
    paths = {0: ()}
    frontier = deque([0])
    while frontier:
        current = frontier.popleft()
        for column, action in generators.items():
            candidate = current ^ column
            if candidate not in paths:
                paths[candidate] = (*paths[current], action)
                assert len(paths[candidate]) == len(set(paths[candidate]))
                frontier.append(candidate)
    assert len(paths) == space
    return paths


def independently_minimum(trace, actions, space):
    columns = {action: sum(1 << i for i, row in enumerate(trace.basis) if action in trace.raw[row])
               for action in actions}
    limits = [0] + [len(actions) + 1] * (space - 1)
    for column in columns.values():
        limits = [min(n, limits[s ^ column] + 1) for s, n in enumerate(limits)]
    return columns, limits


def relift(base, old, actions):
    moves = {}
    anonymous = {(p, t): g for p, t, g in old['predictions']}
    charts = {int(g): table for g, table in old['charts'].items()}
    for p, (word, row) in enumerate(zip(base.words, base.rows)):
        preceding = 1
        previous = 0
        for t, (a, observed) in enumerate(zip(word, row), 1):
            name = anonymous[p, t] if observed is None else observed
            current = reset_sign(p, old['reset']) * charts[old['groups'][p]][name]
            s = -1 if a in actions else 1
            offset = -s * preceding * (current - previous) % base.prime
            move = s, offset
            assert moves.setdefault(a, move) == move
            preceding *= s
            previous = current
    return {**old, 'moves': moves}


def main():
    began, wall = total_cpu(), monotonic()
    native = load(RESULTS / 'native_union.json')
    assert native['state'] == 'SAT'
    controls = load(RESULTS / 'native_controls.json')
    assert digest(BINARY) == controls['binary_sha256'] and digest(SOURCE) == controls['source_sha256']
    source, shape = reconstruct()
    masks, _ = registered(shape)
    other, csv_shape, _ = independent_inventory()
    csv_masks, _ = registered(csv_shape)
    assert masks == csv_masks and source.words == other.words
    rows = erase(source.rows, masks['union'])
    base = Reflected(source.words, rows, PRIME)
    independent = Reflected(other.words, erase(other.rows, csv_masks['union']), PRIME)
    source_masks = [base.raw_mask(tie) for tie in base.basis]
    columns = {action: sum(1 << i for i, mask in enumerate(source_masks) if mask & (1 << j))
               for j, action in enumerate(base.actions)}
    paths = shortest_words(columns, base.signatures)
    literal = LiteralTrace(independent.words, independent.rows, PRIME, base.basis)
    comparison, limits = independently_minimum(literal, independent.actions, base.signatures)
    assert columns == comparison and [len(paths[s]) for s in range(base.signatures)] == limits
    initial = native['witness']
    upper = limits[initial['signature']]
    best = relift(base, initial, paths[initial['signature']])
    replay_start = total_cpu()
    replay = check_decks(independent, best)
    replay_cpu = total_cpu() - replay_start
    original = unpacked(load(RESULTS / 'two_union.json')['outcome'])
    confirmed = load(RESULTS / 'two_audit.json')['arms']['union']
    assert not confirmed['replay_cap'] and confirmed['field_excluded_representatives'] == len(original['records'])
    reps, sizes = representatives(len(rows), tuple(original['active']))
    covered = {(tuple(group), orient, sig) for (group, orient), sig, _ in original['records']}
    extra = RESULTS / 'chart_sum_audit.json'
    if extra.is_file():
        additional = load(RESULTS / 'chart_sum_search.json')['proofs']
        for proof in additional[:load(extra)['proofs_replayed']]:
            group, orient = proof['representative']
            covered.add((tuple(group), orient, proof['signature']))
    census = {}
    candidates = []
    for (group, orientation), weight in sizes.items():
        for sig, cost in enumerate(limits):
            level = census.setdefault(cost, Counter())
            level['full_faces'] += weight
            if (group, orientation, sig) in covered:
                level['full_faces_excluded'] += weight
            else:
                level['live_representatives'] += 1
                level['live_full_faces'] += weight
                if cost < upper:
                    candidates.append((cost, group, orientation, sig))
    attempts = []
    for i, (cost, group, orient, sig) in enumerate(sorted(candidates)):
        if cost >= upper or total_cpu() - began >= 138:
            break
        labels, reset = reps[group, orient]
        model = Tagged(base, labels)
        field = model.system(reset, sig)
        obstruction, forms = model.projected(field)
        assert obstruction is None
        choice, stats = Projected(forms, PRIME).complete((SEED + i) % (1 << 32), .35, .35)
        attempts.append({'representative': [group, orient, sig], 'reflections': cost, **stats})
        if choice is None:
            continue
        updated = relift(base, model.witness(field, choice, reset, sig), paths[sig])
        replay_start = total_cpu()
        replay = check_decks(independent, updated)
        replay_cpu += total_cpu() - replay_start
        best, upper = updated, cost
    lower = next(cost for cost, row in sorted(census.items()) if row['live_representatives'])
    negative = sorted(a for a, (s, _) in best['moves'].items() if s < 0)
    assert len(negative) == upper
    report = {'bounds': [lower, upper], 'exact': lower == upper, 'reflection_actions': negative,
              'columns_nonzero': sum(bool(c) for c in columns.values()), 'quotient_costs': limits,
              'census': census, 'attempts': attempts, 'witness': best, 'physical': replay,
              'search_cpu_seconds': total_cpu() - began - replay_cpu,
              'replay_cpu_seconds': replay_cpu, 'wall_seconds': monotonic() - wall}
    save('minimum_reflections', report)
    print('masked two-chart reflection bounds', [lower, upper], 'reflecting actions', negative,
          'cheaper candidates tested', len(attempts), flush=True)


def restore():
    began, wall = total_cpu(), monotonic()
    primary, shape = reconstruct()
    other, csv_shape, _ = independent_inventory()
    masks, _ = registered(shape)
    csv_masks, _ = registered(csv_shape)
    assert masks == csv_masks and primary.words == other.words
    result = {}
    for label, name in (('dihedral', 'native_union'), ('rotations', 'minimum_reflections')):
        path = RESULTS / f'{name}.json'
        witness = load(path)['witness']
        predicted = {(p, t): g for p, t, g in witness['predictions']}
        assert set(predicted) == masks['union']
        json_cut = {(p, t) for (p, t), g in predicted.items() if primary.rows[p][t - 1] != g}
        csv_cut = {(p, t) for (p, t), g in predicted.items() if other.rows[p][t - 1] != g}
        assert json_cut == csv_cut and json_cut
        retained = Reflected(other.words, erase(other.rows, csv_cut), PRIME)
        trimmed = {**witness, 'predictions': [[p, t, predicted[p, t]] for p, t in sorted(csv_cut)]}
        audit = check_decks(retained, trimmed)
        result[label] = {'remaining_erasure_upper': len(csv_cut), 'cut': sorted(csv_cut),
                         'restored': sorted(masks['union'] - csv_cut),
                         'physical': audit, 'source_sha256': digest(path)}
    save('restored_union', {'arms': result, 'replay_cpu_seconds': total_cpu() - began,
                            'wall_seconds': monotonic() - wall})
    print({name: row['remaining_erasure_upper'] for name, row in result.items()}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('minimum', 'restore'), nargs='?', default='minimum')
    restore() if parser.parse_args().stage == 'restore' else main()
