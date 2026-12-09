"""Census scale gauges within components of the shared-action graph."""

import argparse
from collections import Counter, defaultdict
from itertools import islice, product
from random import Random
from time import monotonic, process_time

from reflected434 import Reflected, erase, independent_inventory, reconstruct, sign
from affine434 import affine_physical, collision, resets
from commute_linear import Echelon, add_scaled
from replay434 import LiteralTrace
from run434 import PRIME, RESULTS, load, registered, save


SEED = 43420261211


def components(words, by_visit):
    remaining = set(range(len(words)))
    touching = {p: set() for p in remaining}
    for visits in by_visit.values():
        panels = {p for p, _ in visits}
        for p in panels:
            touching[p].update(panels)
    result = []
    while remaining:
        scanned = {min(remaining)}
        last = set()
        while scanned != last:
            last = scanned.copy()
            scanned.update(*(touching[p] for p in last))
        remaining.difference_update(scanned)
        result.append(tuple(sorted(scanned)))
    return sorted(result, key=lambda group: (-len(group), group))


def cut_controls(words):
    rng = Random(SEED)
    stats = Counter()
    for _ in range(8):
        chart = dict(enumerate(rng.sample(range(PRIME), PRIME)))
        charts = [(rng.randrange(1, PRIME), rng.randrange(PRIME)) for _ in words]
        moves = {a: (rng.choice((1, -1)), rng.randrange(PRIME)) for a in dict.fromkeys(sum(words, ()))}
        with_cuts = resets(chart, charts, PRIME)
        no_cuts = resets(chart, [(factor, 0) for factor, _ in charts], PRIME)
        absorbed = moves.copy()
        for (_, cut), word in zip(charts, words):
            s, b = absorbed[word[0]]
            absorbed[word[0]] = s, (b + s * cut) % PRIME
        physical, n = affine_physical(words, with_cuts, moves, PRIME)
        copied, k = affine_physical(words, no_cuts, absorbed, PRIME)
        assert physical == copied and n == k
        stats.update(plants=1, reads=sum(map(len, words)), reverse_visits=n + k)
    return stats


def visit_map(words):
    result = defaultdict(list)
    for p, word in enumerate(words):
        for t, action in enumerate(word, 1):
            result[action].append((p, t))
    return result


def first_only(words, visits):
    first = [word[0] for word in words]
    assert len(set(first)) == len(words)
    assert all(visits[a] == [(p, 1)] for p, a in enumerate(first))
    return first


def canonical_signatures(rows):
    """Keep the first original quotient value for each distinct local image."""
    hold = {}
    for i, pattern in enumerate(rows):
        hold.setdefault(pattern, i)
    return hold


def production(base, group):
    selected = [(i, base.steps[left], base.steps[right])
                for i, (left, right) in enumerate(base.clauses) if base.steps[right].panel in group]
    assert all(a.panel in group for _, a, _ in selected)
    phases = canonical_signatures(tuple(sign(base.forms[i], sig) for i, _, _ in selected)
                                  for sig in range(base.signatures))
    endpoint = [(a.panel, a.previous, a.current, b.panel, b.previous, b.current)
                for _, a, b in selected]
    names = sorted({site for _, old_a, now_a, _, old_b, now_b in endpoint
                    for site in (old_a, now_a, old_b, now_b) if site < PRIME})

    def test(ratios, scalars, sig):
        field = Echelon(PRIME)
        for (_, old_a, now_a, _, old_b, now_b), ratio in zip(endpoint, ratios):
            row = {}
            for col, weight in ((now_a, -ratio), (old_a, ratio), (now_b, 1), (old_b, -1)):
                if col != base.start:
                    add_scaled(row, {col: 1}, weight, PRIME)
            field.insert(row)
        return collision(field, names)

    return phases, [(a.panel, b.panel) for _, a, b in selected], test


def independent(literal, group):
    selected = [(i, a, b) for i, (a, b) in enumerate(literal.ties) if b[0] in group]
    assert all(a[0] in group for _, a, _ in selected)
    raw_phases = [literal.ties_at(sig, 0) for sig in range(1 << len(literal.basis))]
    phases = canonical_signatures(tuple(phase[i] for i, _, _ in selected) for phase in raw_phases)
    visits = {action: cells for action, cells in literal.visits.items()
              if len(cells) > 1 and cells[0][0] in group}
    assert all(p in group for cells in visits.values() for p, _ in cells)
    sites, latent = {}, {}
    named = set()
    for cells in visits.values():
        for p, t in cells:
            for time in (t - 1, t):
                if not time:
                    continue
                key = literal.current[p, time]
                if key[0] == 'name':
                    col = PRIME - 1 - key[1]
                    named.add(col)
                else:
                    col = latent.setdefault(key, PRIME + len(latent))
                sites[p, time] = col
    names = sorted(named)
    next_column = PRIME + len(sites)
    action_signs = {sig: literal.action_signs(sig) for sig in phases.values()}
    # Explicit offsets retain the first occurrence as a row. Its columns pivot
    # before the named chart and before any anonymous read.
    coefficients = {}
    for sig, negative in action_signs.items():
        for j, cells in enumerate(visits.values()):
            for p, t in cells:
                coefficients[sig, p, t] = (next_column + j,
                                             (-1) ** len(literal.prefix[p, t - 1] & negative))

    def test(ratios, scales, sig):
        field = Echelon(PRIME)
        for cells in visits.values():
            for p, t in cells:
                offset, orientation = coefficients[sig, p, t]
                row = {offset: -orientation % PRIME}
                add_scaled(row, {sites[p, t]: 1}, scales[p], PRIME)
                if t > 1:
                    add_scaled(row, {sites[p, t - 1]: 1}, -scales[p], PRIME)
                field.insert(row)
        return collision(field, names)

    return phases, [(a[0], b[0]) for _, a, b in selected], test


def scan(base, component_order, deadline, prior=None):
    path = None if prior is None else LiteralTrace(base.words, base.rows, PRIME, base.basis)
    receipts = []
    for j, group in enumerate(component_order):
        if prior is None:
            phases, endpoints, test = production(base, group)
            maximum = (PRIME - 1) ** (len(group) - 1) * len(phases)
        else:
            phases, endpoints, test = independent(path, group)
            old = prior[j]
            assert tuple(old['panels']) == group
            maximum = old['visited']
            assert list(phases.values()) == old['signatures']
        expected = (PRIME - 1) ** (len(group) - 1) * len(phases)
        cache = {}
        closed = []
        example = None
        inverse = {i: pow(i, -1, PRIME) for i in range(1, PRIME)}
        for values in product(range(1, PRIME), repeat=len(group) - 1):
            scalars = dict(zip(group, (1, *values)))
            unsigned = [scalars[p] * inverse[scalars[q]] % PRIME for p, q in endpoints]
            for parity, sig in phases.items():
                if len(closed) == maximum or process_time() >= deadline:
                    break
                ratios = tuple(s * u % PRIME for u, s in zip(unsigned, parity))
                if ratios not in cache:
                    cache[ratios] = test(ratios, scalars, sig)
                answer = cache[ratios]
                closed.append('1' if answer else '0')
                if example is None and not answer:
                    example = {'scale_factors': [scalars[p] for p in group], 'signature': sig}
            if len(closed) == maximum or process_time() >= deadline:
                break
        record = {'panels': group, 'tied_rows': len(endpoints), 'signatures': list(phases.values()),
                  'expected': expected, 'visited': len(closed), 'unique_systems': len(cache),
                  'linear_exclusions': closed.count('1'), 'local_survivors': closed.count('0'),
                  'first_local_survivor': example}
        if prior is None:
            record['flags'] = ''.join(closed)
        else:
            assert ''.join(closed) == old['flags'][:len(closed)]
        receipts.append(record)
        print('scale component', group, 'checked', len(closed), 'excluded', closed.count('1'),
              'expected', expected, flush=True)
    return receipts


def joined_departure(stage):
    """Keep both action components in one chart, with at most one scale change."""
    began, wall = process_time(), monotonic()
    if stage == 'depart':
        source, shape = reconstruct()
        prior = None
        deadline = began + 239
    else:
        source, shape, _ = independent_inventory()
        prior = load(RESULTS / 'depart.json')
        deadline = began + 99
    masks, _ = registered(shape)
    template = Reflected(source.words, erase(source.rows, masks['union']), PRIME)
    active = tuple(sorted({template.steps[i].panel for tie in template.clauses for i in tie}))
    literal = LiteralTrace(template.words, template.rows, PRIME, template.basis)
    phases, ends, check = (production(template, active) if prior is None else independent(literal, active))
    assert len(active) == 5 and len(phases) == template.signatures == 64
    # Keep weights for every sign assignment, even when the effective row vector is identical.
    orientations = {}
    for polarity, sig in phases.items():
        for negative in product((False, True), repeat=len(active)):
            reset = {p: -1 if bit else 1 for p, bit in zip(active, negative)}
            code = tuple(s * reset[p] * reset[q] for s, (p, q) in zip(polarity, ends))
            stored = orientations.setdefault(code, {'weight': 0, 'signature': sig, 'signs': reset})
            stored['weight'] += 1
    all_faces = 64 * (1 << len(active))
    assert sum(entry['weight'] for entry in orientations.values()) == all_faces
    settings = [(None, 1), *product(active, range(2, 42))]
    unique, records = {}, []
    for panel, factor in settings:
        if process_time() >= deadline:
            break
        magnitudes = {p: factor if p == panel else 1 for p in active}
        inverse = pow(factor, -1, PRIME)
        ratio = tuple(factor if p == panel else inverse if q == panel else 1 for p, q in ends)
        if panel is not None:
            ratio = tuple(1 if p == q else r for (p, q), r in zip(ends, ratio))
        flags = []
        excluded = 0
        for signed, entry in orientations.items():
            if process_time() >= deadline:
                break
            vector = tuple(s * r % PRIME for s, r in zip(signed, ratio))
            if vector not in unique:
                scales = {p: magnitudes[p] * entry['signs'][p] for p in active}
                unique[vector] = check(vector, scales, entry['signature'])
            closed = unique[vector]
            flags.append('1' if closed else '0')
            excluded += closed * entry['weight']
        record = {'panel': panel, 'factor': factor, 'linear_exclusions': excluded,
                  'expected': all_faces, 'flag_count': len(flags)}
        if prior is None:
            record['flags'] = ''.join(flags)
        else:
            saved = prior['settings'][len(records)]
            assert (panel, factor) == (saved['panel'], saved['factor'])
            assert ''.join(flags) == saved['flags'][:len(flags)]
        records.append(record)
        if prior is not None and len(records) == len(prior['settings']):
            break
    assert records[0]['linear_exclusions'] == all_faces
    result = {'active_panels': active, 'settings': records, 'effective_signatures': len(orientations),
              'subcases': len(settings) * all_faces, 'unique_systems': len(unique),
              'fully_excluded_settings': sum(row['linear_exclusions'] == all_faces for row in records),
              'checked_exclusions': sum(row['linear_exclusions'] for row in records)}
    save(stage, {**result, ('search_cpu_seconds' if prior is None else 'replay_cpu_seconds'): process_time() - began,
                 'wall_seconds': monotonic() - wall})
    print(stage, {k: v for k, v in result.items() if k != 'settings'}, flush=True)


def rotation_two_scale(stage):
    """Two absolute scale types with arbitrary reset signs, retaining pure rotations."""
    began, wall = process_time(), monotonic()
    if stage == 'two_scales':
        source, shape = reconstruct()
        prior = None
        deadline = began + 44
    else:
        source, shape, _ = independent_inventory()
        prior = load(RESULTS / 'two_scales.json')
        deadline = began + 19.5
    already = 0
    earlier = None
    if stage == 'two_scales_tail':
        earlier = load(RESULTS / 'two_scales_audit.json')
        already = earlier['tested']
        assert earlier['linear_exclusions'] == already < prior['tested']
        deadline = began + 7.5
    assert load(RESULTS / 'depart_audit.json')['fully_excluded_settings'] == 201
    masks, _ = registered(shape)
    template = Reflected(source.words, erase(source.rows, masks['union']), PRIME)
    literal = LiteralTrace(template.words, template.rows, PRIME, template.basis)
    assert components(template.words, literal.visits)[:2] == [(6, 7, 8), (1, 2)]
    active = (1, 2, 6, 7, 8)
    _, ends, check = production(template, active) if prior is None else independent(literal, active)
    controls = [] if earlier is None else earlier['controls']
    rng = Random(43420261212)
    for i in range(8 if earlier is None else 0):
        scale = rng.randrange(2, 42)
        outlier = rng.choice(active[2:])
        majority = 1 if i % 2 == 0 else scale
        minority = scale if majority == 1 else 1
        magnitudes = {p: (scale if p == 2 else 1) if p < 6 else (minority if p == outlier else majority)
                      for p in range(len(source.words))}
        charts = [(rng.choice((1, -1)) * magnitudes[p] % PRIME, rng.randrange(PRIME))
                  for p in range(len(source.words))]
        coordinates = dict(enumerate(rng.sample(range(PRIME), PRIME)))
        moves = {a: (1, rng.randrange(PRIME)) for a in dict.fromkeys(sum(source.words, ()))}
        reads, visits = affine_physical(source.words, resets(coordinates, charts, PRIME), moves, PRIME)
        control = Reflected(source.words, erase(reads, masks['union']), PRIME)
        proof = LiteralTrace(control.words, control.rows, PRIME, control.basis)
        _, local_ends, validate = (production(control, active) if prior is None else independent(proof, active))
        signed = {p: scale for p, (scale, _) in enumerate(charts)}
        ratios = tuple(signed[p] * pow(signed[q], -1, PRIME) % PRIME for p, q in local_ends)
        assert not validate(ratios, signed, 0)
        controls.append({'positive': i, 'reads': sum(map(len, reads)), 'reverse_visits': visits})
    cache, flags = {}, []
    first_survivor = None
    menu = product(range(2, 42), active[2:], (False, True), range(32))
    for rate, outlier, reciprocal, orientation in islice(menu, already, None):
        if process_time() >= deadline:
            break
        if prior is not None and already + len(flags) >= prior['tested']:
            break
        chosen = pow(rate, -1, PRIME) if reciprocal else rate
        # The 32 orientation settings include uniform sign flips within each component.
        scales = {p: (-1 if orientation & (1 << i) else 1)
                  * (rate if p == 2 else chosen if p == outlier else 1) % PRIME for i, p in enumerate(active)}
        ratios = tuple(scales[p] * pow(scales[q], -1, PRIME) % PRIME for p, q in ends)
        if ratios not in cache:
            cache[ratios] = check(ratios, scales, 0)
        obstruction = cache[ratios]
        flags.append('1' if obstruction else '0')
        if not obstruction and first_survivor is None:
            first_survivor = {'rate': rate, 'late_outlier': outlier, 'reciprocal': reciprocal,
                              'orientation': orientation, 'active_scales': scales}
    encoded = ''.join(flags)
    record = {'expected': 7680, 'first_index': already, 'tested': len(flags), 'linear_exclusions': flags.count('1'),
              'unique_systems': len(cache), 'first_survivor': first_survivor, 'controls': controls}
    if prior is None:
        record['flags'] = encoded
    else:
        assert encoded == prior['flags'][already:already + len(flags)] and controls == prior['controls']
    save(stage, {**record, ('search_cpu_seconds' if prior is None else 'replay_cpu_seconds'): process_time() - began,
                 'wall_seconds': monotonic() - wall})
    print(stage, {k: v for k, v in record.items() if k not in ('flags', 'controls')}, flush=True)


def main(stage):
    began, wall = process_time(), monotonic()
    if stage == 'search':
        source, shape = reconstruct()
        visits = visit_map(source.words)
        ordered = components(source.words, visits)
        first = first_only(source.words, visits)
        qualification = cut_controls(source.words)
        prior = None
        deadline = began + 299
    else:
        source, shape, _ = independent_inventory()
        prior = load(RESULTS / 'scale_search.json')
        trace = LiteralTrace(source.words, source.rows, PRIME, prior['basis'])
        ordered = components(source.words, trace.visits)
        first = first_only(source.words, trace.visits)
        assert prior['first_only'] == first
        qualification = prior['controls']
        deadline = began + 169
    masks, _ = registered(shape)
    arms = {}
    for arm, mask in masks.items():
        model = Reflected(source.words, erase(source.rows, mask), PRIME)
        assert model.rank == 6
        arms[arm] = scan(model, ordered, deadline, None if prior is None else prior['arms'][arm])
    save('scale_' + stage, {'arms': arms, 'basis': model.basis, 'first_only': first, 'controls': qualification,
                            ('search_cpu_seconds' if prior is None else 'replay_cpu_seconds'): process_time() - began,
                            'wall_seconds': monotonic() - wall, 'seed': SEED})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('search', 'audit', 'depart', 'depart_audit',
                                         'two_scales', 'two_scales_audit', 'two_scales_tail'))
    stage = parser.parse_args().stage
    if stage.startswith('depart'):
        joined_departure(stage)
    elif stage.startswith('two_scales'):
        rotation_two_scale(stage)
    else:
        main(stage)
