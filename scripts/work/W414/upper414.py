"""Bounded constructive search for a full deck after additional erasures."""

import argparse
from collections import Counter, defaultdict
from heapq import heappop, heappush
from itertools import accumulate
from random import Random
from time import monotonic, process_time

from run414 import (MaskedModel, ProofTrace, SEED, erase, independent_inventory, load, paired_plant, physical_replay,
                    reconstruct, save)
from column_transport import bind, bitmap, bits
from commute_linear import BudgetReached, checkpoint, find_injective
from dihedral414 import linear_face, quotient
from follow414 import union_mask
from projected import parity
from robust414 import ErasureSpace, SupportAudit, open_cover, signature_from_moves, unpacked_reason
from short414 import RunAudit, physical_columns, prefix_forms, transport_pool


MAX_EXTRA = 28
SEARCH_SEED = 20261205414


def greedy_hit(supports, rng=None):
    incidence = defaultdict(int)
    for i, mask in enumerate(sorted(supports)):
        for loc in bits(mask):
            incidence[loc] |= 1 << i
    all_support = (1 << len(supports)) - 1
    remain = all_support
    mask = 0
    noise = {loc: (rng.random() if rng is not None else -loc) for loc in incidence}
    while remain:
        cell = max(incidence, key=lambda loc: (bin(incidence[loc] & remain).count('1'), noise[loc]))
        remain &= ~incidence[cell]
        mask |= 1 << cell
    for cell in reversed(tuple(bits(mask))):
        alternative = mask ^ (1 << cell)
        if all(alternative & support for support in supports):
            mask = alternative
    return mask


def flexible_witness(space, signature, extra, deadline):
    erased = {space.cells[i] for i in bits(space.erased | extra)}
    model = MaskedModel(space.words, erase(space.rows, erased), space.prime)
    basis, forms, alternatives = quotient(model)
    assert basis == space.basis and forms == space.forms
    prime = model.prime
    field = linear_face(model, alternatives, forms, signature)
    if model.cards:
        field.insert({model.cards[0]: 1})
    if len(model.cards) > 1:
        field.insert({model.cards[1]: 1, -1: prime - 1})
    all_forms = {var: field.reduce({var: 1})[0] for var in model.variables}
    counts = Counter(k for g in model.cards for k in all_forms[g] if k >= 0)
    private = {}
    for glyph in model.cards:
        loose = sorted(k for k in all_forms[glyph] if counts[k] == 1)
        if loose:
            private[glyph] = loose[0]
    coupled = [g for g in model.cards if g not in private]
    coupled_counts = Counter(k for g in coupled for k in all_forms[g] if k >= 0)
    parameters = sorted(coupled_counts, key=lambda x: (-coupled_counts[x], x))
    forms = [tuple(all_forms[g].get(k, 0) for k in (-1, *parameters)) for g in coupled]
    try:
        answer, nodes = find_injective([(0,) * (len(parameters) + 1), *forms], prime, deadline)
    except BudgetReached:
        return None, {'completion_cap': 1}
    stats = {'coupled_names': len(coupled), 'private_names': len(private), 'completion_nodes': nodes}
    if answer is None:
        return None, stats
    values = {-1: 1, **dict(zip(parameters, answer))}

    def evaluate(expression):
        return sum(coef * values.get(k, 0) for k, coef in expression.items()) % prime

    vacant = iter(sorted(set(range(prime)) - {evaluate(all_forms[g]) for g in coupled}))
    for glyph, var in private.items():
        form = all_forms[glyph]
        values[var] = (next(vacant) - evaluate(form)) * pow(form[var], -1, prime) % prime
    chart = {var: evaluate(form) for var, form in all_forms.items()}
    assert len({chart[g] for g in model.cards}) == len(model.cards)
    return model.witness(chart, basis, signature), stats


def support_menu(words, rows, shape, base, deadline):
    space = ErasureSpace(words, rows, 83, base)
    basis, forms = prefix_forms(MaskedModel(words, rows, 83), shape)
    assert basis == space.basis
    indices = {cell: i for i, cell in enumerate(space.cells)}
    maps = physical_columns(bind(shape, rows), shape, base)
    catalog, _, _ = transport_pool(maps, shape[1], indices, 83, deadline)
    supports = {sig: set() for sig in range(1 << len(basis))}
    for signs, items in catalog.items():
        for sig, known in supports.items():
            if all((-1) ** parity(forms[r] & sig) == sign for r, sign in signs):
                known.update(items)
    return space, supports


def constructive(words, rows, shape, base, deadline, floor=0, on_improvement=None):
    stats, best = Counter(), None
    try:
        space, supports = support_menu(words, rows, shape, base, deadline)
    except BudgetReached:
        return {'status': 'UNKNOWN', 'stats': {'inventory_cap': 1}, 'best': None}
    rng = Random(SEARCH_SEED)
    ranked = sorted(supports, key=lambda sig: (len(tuple(bits(greedy_hit(supports[sig])))), sig))[:16]
    stats['ranked_signatures'] = len(ranked)
    seen = defaultdict(set)
    touched = sorted({cell for signed in space.ties for endpoints in signed for cell in endpoints
                      if cell != space.reset and not (space.erased >> cell & 1)})
    try:
        for attempt in range(128):
            for sig in ranked:
                checkpoint(deadline)
                stats['proposals'] += 1
                extra = greedy_hit(supports[sig], rng if attempt else None)
                limit = min(MAX_EXTRA, best['extra'] - 1) if best is not None else MAX_EXTRA
                if extra in seen[sig] and len(tuple(bits(extra))) < limit:
                    # Preserve every existing hit while opening one fresh coordinate.
                    fresh = [x for x in touched if not extra >> x & 1 and (extra | (1 << x)) not in seen[sig]]
                    if fresh:
                        extra |= 1 << rng.choice(fresh)
                if extra in seen[sig] or len(tuple(bits(extra))) > limit:
                    stats['duplicate_or_oversize'] += 1
                    continue
                seen[sig].add(extra)
                reason = space.derive(sig, extra, reverse=attempt % 2 == 1)
                if reason is not None:
                    support, _ = reason
                    assert not extra & support and support not in supports[sig]
                    supports[sig].add(support)
                    stats['collision_supports'] += 1
                    continue
                stats['collision_free'] += 1
                witness, attempt_stats = flexible_witness(space, sig, extra, min(deadline, process_time() + 4))
                stats.update(attempt_stats)
                if witness is None:
                    if not attempt_stats.get('completion_cap') and len(tuple(bits(extra))) == limit:
                        stats['full_budget_completion_misses'] += 1
                    continue
                cells = [space.cells[x] for x in bits(extra)]
                replay = physical_replay(words, erase(rows, base | set(cells)), 83, witness)
                best = {'extra': len(cells), 'cells': cells, 'signature': sig, 'basis': space.basis,
                        'witness': witness, 'replay': replay}
                if on_improvement:
                    on_improvement(best, stats)
                if len(cells) <= floor:
                    return {'status': 'SAT', 'stats': stats, 'best': best, 'ranked_signatures': ranked}
    except BudgetReached:
        stats['global_cap'] += 1
    return {'status': 'SAT' if best is not None else 'UNKNOWN', 'stats': stats, 'best': best,
            'ranked_signatures': ranked}


def add_checked_supports(space, supports, shape, base):
    prior = load('short_search')
    tie = SupportAudit(space.words, space.rows, 83, space.basis, base)
    run = RunAudit(space.words, space.rows, 83, shape, space.basis, base)
    for kind in ('complete_cover', 'frontier'):
        record = open_cover(prior[kind])
        assert record['basis'] == space.basis
        for raw, face in record['faces'].items():
            signature = int(raw)
            for proof in face.get('proofs', ()):
                if proof['kind'] == 'run':
                    support = run.check(proof, signature)
                else:
                    assert proof['kind'] == 'tie'
                    support = tie.check(signature, unpacked_reason(proof))
                supports[signature].add(support)


def constructive_priority(words, rows, shape, base, deadline, floor=0, on_improvement=None, seed_checked=False):
    stats, best = Counter(), None
    try:
        space, supports = support_menu(words, rows, shape, base, deadline)
    except BudgetReached:
        return {'status': 'UNKNOWN', 'stats': {'inventory_cap': 1}, 'best': None}
    if seed_checked:
        add_checked_supports(space, supports, shape, base)
    rng = Random(SEARCH_SEED)
    seen = defaultdict(set)
    touched = sorted({cell for signed in space.ties for endpoints in signed for cell in endpoints
                      if cell != space.reset and not (space.erased >> cell & 1)})
    queue = []

    def enqueue(signature, attempt):
        if attempt >= 128:
            return
        extra = greedy_hit(supports[signature], rng if attempt else None)
        if extra in seen[signature] and len(tuple(bits(extra))) < MAX_EXTRA:
            fresh = [x for x in touched if not extra >> x & 1 and (extra | (1 << x)) not in seen[signature]]
            if fresh:
                extra |= 1 << rng.choice(fresh)
        heappush(queue, (len(tuple(bits(extra))), attempt, signature, extra))

    for sig in supports:
        enqueue(sig, 0)
    stats['ranked_signatures'] = len(queue)
    try:
        while queue:
            checkpoint(deadline)
            size, attempt, sig, extra = heappop(queue)
            stats['proposals'] += 1
            limit = min(MAX_EXTRA, best['extra'] - 1) if best is not None else MAX_EXTRA
            if size > limit or extra in seen[sig]:
                stats['duplicate_or_oversize'] += 1
                enqueue(sig, attempt + 1)
                continue
            seen[sig].add(extra)
            reason = space.derive(sig, extra, reverse=attempt % 2 == 1)
            if reason is not None:
                support, _ = reason
                assert not extra & support and support not in supports[sig]
                supports[sig].add(support)
                stats['collision_supports'] += 1
                enqueue(sig, attempt + 1)
                continue
            stats['collision_free'] += 1
            witness, attempt_stats = flexible_witness(space, sig, extra, min(deadline, process_time() + 4))
            stats.update(attempt_stats)
            if witness is not None:
                cells = [space.cells[x] for x in bits(extra)]
                replay = physical_replay(words, erase(rows, base | set(cells)), 83, witness)
                best = {'extra': len(cells), 'cells': cells, 'signature': sig, 'basis': space.basis,
                        'witness': witness, 'replay': replay}
                if on_improvement:
                    on_improvement(best, stats)
                if len(cells) <= floor:
                    break
            enqueue(sig, attempt + 1)
    except BudgetReached:
        stats['global_cap'] += 1
    return {'status': 'SAT' if best is not None else 'UNKNOWN', 'stats': stats, 'best': best}


def restore_agreeing(space, witness, extra, base):
    original = set(extra)
    restored = {(p, t) for p, t, glyph in witness['predictions']
                if (p, t) in original and glyph == space.rows[p][t - 1]}
    if not restored:
        return sorted(original), witness
    coords = witness['coordinates'].copy()
    remaining = dict(zip(sorted(set(range(83)) - coords.keys()), sorted(set(range(83)) - set(coords.values()))))
    for p, t in restored:
        glyph = space.rows[p][t - 1]
        if glyph not in coords:
            coords[glyph] = remaining[glyph]
    predictions = [[p, t, g] for p, t, g in witness['predictions'] if (p, t) in base or (p, t) not in restored]
    return sorted(original - restored), {**witness, 'coordinates': coords, 'predictions': predictions}


def constructive_full(words, rows, shape, base, deadline, floor=0, on_improvement=None, seed_checked=False):
    stats, best = Counter(), None
    try:
        space, supports = support_menu(words, rows, shape, base, deadline)
    except BudgetReached:
        return {'status': 'UNKNOWN', 'stats': {'inventory_cap': 1}, 'best': None}
    if seed_checked:
        add_checked_supports(space, supports, shape, base)
    counts = Counter(cell for signed in space.ties for endpoints in signed for cell in endpoints
                     if cell != space.reset and not (space.erased >> cell & 1))
    cells = sorted(counts)
    weights = tuple(accumulate(counts[cell] ** 2 for cell in cells))
    assert len(cells) >= MAX_EXTRA
    ranked = sorted(supports, key=lambda sig: (len(tuple(bits(greedy_hit(supports[sig])))), sig))
    rng = Random(SEARCH_SEED)
    seen = defaultdict(set)
    try:
        for attempt in range(48):
            for sig in ranked:
                checkpoint(deadline)
                stats['proposals'] += 1
                extra = greedy_hit(supports[sig], rng if attempt else None)
                size = len(tuple(bits(extra)))
                if size > MAX_EXTRA:
                    stats['oversize_greedy'] += 1
                    continue
                while size < MAX_EXTRA:
                    cell = rng.choices(cells, cum_weights=weights)[0]
                    if not (extra >> cell & 1):
                        extra |= 1 << cell
                        size += 1
                if extra in seen[sig]:
                    stats['duplicate'] += 1
                    continue
                seen[sig].add(extra)
                reason = space.derive(sig, extra, reverse=attempt % 2 == 1)
                if reason is not None:
                    support, _ = reason
                    assert not extra & support and support not in supports[sig]
                    supports[sig].add(support)
                    stats['collision_supports'] += 1
                    continue
                stats['collision_free'] += 1
                witness, attempt_stats = flexible_witness(space, sig, extra, min(deadline, process_time() + 4))
                stats.update(attempt_stats)
                if witness is None:
                    continue
                selected, witness = restore_agreeing(space, witness, [space.cells[x] for x in bits(extra)], base)
                replay = physical_replay(words, erase(rows, base | set(selected)), 83, witness)
                if best is None or len(selected) < best['extra']:
                    best = {'extra': len(selected), 'cells': selected, 'signature': sig, 'basis': space.basis,
                            'witness': witness, 'replay': replay}
                    if on_improvement:
                        on_improvement(best, stats)
                if len(selected) <= floor:
                    return {'status': 'SAT', 'stats': stats, 'best': best}
    except BudgetReached:
        stats['global_cap'] += 1
    return {'status': 'SAT' if best is not None else 'UNKNOWN', 'stats': stats, 'best': best}


def controls(mode='initial'):
    began, wall = process_time(), monotonic()
    primary, shape = reconstruct()
    base = union_mask(shape)
    space = ErasureSpace(primary.words, primary.rows, 83, base)
    selected = sorted({c for tied in space.ties for endpoints in tied for c in endpoints
                       if c != space.reset and not space.erased >> c & 1})[:2]
    defects = [space.cells[i] for i in selected]
    trials = []
    rng = Random(SEED)
    for draw in range(1, 65):
        packet = paired_plant(primary.words, primary.actions, rng)
        if packet is None:
            continue
        legal, _, planted = packet
        altered = [list(row) for row in legal]
        for amount, (p, t) in enumerate(defects, 1):
            altered[p][t - 1] = (altered[p][t - 1] + amount) % 83
        damaged = tuple(map(tuple, altered))
        given = physical_replay(primary.words, erase(damaged, base | set(defects)), 83,
                                {**planted, 'top': planted['start']}, predict=False)
        assert all(g == legal[p][t - 1] for p, t, g in given['latent_predictions'])
        method = {'initial': constructive, 'priority': constructive_priority, 'full': constructive_full}[mode]
        result = method(primary.words, damaged, shape, base, process_time() + (20 if mode == 'priority' else 10),
                        floor=MAX_EXTRA if mode == 'full' else 2)
        trials.append({'draw': draw, 'status': result['status'], 'stats': result['stats'],
                       'extra': None if result['best'] is None else result['best']['extra']})
        if len(trials) == 8:
            break
    assert len(trials) == 8
    passed = sum(entry['status'] == 'SAT' for entry in trials)
    name = {'initial': 'upper_controls', 'priority': 'upper_priority_controls', 'full': 'upper_full_controls'}[mode]
    save(name, {'trials': trials, 'passed': passed, 'defects': defects,
                'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print('upper controls', passed, [row['extra'] for row in trials], flush=True)


def target(mode='initial'):
    began, wall = process_time(), monotonic()
    pilot = load('upper_controls')
    revised = load('upper_priority_controls') if mode != 'initial' else None
    submitted = load('upper_full_controls') if mode == 'full' else (revised or pilot)
    assert submitted['passed'] >= 6
    primary, shape = reconstruct()
    base = union_mask(shape)
    recommendations = []

    def save_improvement(best, stats):
        recommendations.append({'extra': best['extra'], 'signature': best['signature'], 'proposals': stats['proposals']})
        save('upper_full_incumbent' if mode == 'full' else 'upper_incumbent',
             {'best': best, 'improvements': recommendations, 'cpu_seconds': process_time() - began})
        print('physical upper', best['extra'], 'extra', 'after', stats['proposals'], 'proposals', flush=True)

    spent = pilot['cpu_seconds'] + (revised['cpu_seconds'] if revised else 0)
    if mode == 'full':
        spent += submitted['cpu_seconds'] + load('upper_search')['cpu_seconds']
    deadline = began + 890 - spent
    if mode == 'priority':
        outcome = constructive_priority(primary.words, primary.rows, shape, base, deadline,
                                        floor=load('short_audit')['lower'], on_improvement=save_improvement,
                                        seed_checked=True)
    elif mode == 'full':
        outcome = constructive_full(primary.words, primary.rows, shape, base, deadline,
                                    floor=load('frontier_zero_audit')['lower'], on_improvement=save_improvement,
                                    seed_checked=True)
    else:
        outcome = constructive(primary.words, primary.rows, shape, base, deadline,
                               floor=load('robust_audit')['lower'], on_improvement=save_improvement)
    save('upper_full_search' if mode == 'full' else 'upper_search',
         {**outcome, 'improvements': recommendations, 'cpu_seconds': process_time() - began,
          'wall_seconds': monotonic() - wall})
    print(outcome['status'], outcome['stats'], flush=True)


def audit(mode='initial'):
    began, wall = process_time(), monotonic()
    decision = load('upper_full_search' if mode == 'full' else 'upper_search')
    best = decision['best']
    check = None
    if best is not None:
        csv, shape, _ = independent_inventory()
        base = union_mask(shape)
        more = {tuple(cell) for cell in best['cells']}
        assert len(more) == best['extra'] <= MAX_EXTRA and not base & more
        retained = erase(csv.rows, base | more)
        trace = ProofTrace(csv.words, retained, 83)
        assert trace.signatures(best['basis'])
        moves = {int(a): move for a, move in best['witness']['moves'].items()}
        assert signature_from_moves(trace, best['basis'], moves) == best['signature']
        check = physical_replay(csv.words, retained, 83, best['witness'])
        assert check == best['replay']
    assert process_time() - began < 60
    save('upper_full_audit' if mode == 'full' else 'upper_audit',
         {'status': decision['status'], 'extra': None if best is None else best['extra'],
          'replay': check, 'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print('upper replay', None if best is None else best['extra'], flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'target', 'audit', 'priority_controls', 'priority_target',
                                          'full_controls', 'full_target', 'full_audit'))
    stage = parser.parse_args().stage
    if '_' in stage:
        mode, action = stage.split('_', 1)
        globals()[action](mode=mode)
    else:
        globals()[stage]()
