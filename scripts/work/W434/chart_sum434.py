"""Certify additional masked exclusions with full-chart sums or projective lines."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random
from time import monotonic, process_time

from reflected434 import Reflected, erase, independent_inventory, reconstruct
from commute_linear import Echelon, add_scaled, dense_rref
from run434 import PRIME, RESULTS, load, registered, save, gather_rows
from two_charts434 import (SEED, Tagged, adjacent_literal, budget_available, literal_group,
                          paired_control, representatives, unpacked)


def chart_sums(model, field):
    observed = defaultdict(set)
    for group, glyph in model.named:
        observed[group].add(glyph)
    names = set(model.named)
    for group, glyphs in observed.items():
        if len(glyphs) >= model.prime - 1:
            row = {model.column(group, g): 1 for g in range(model.prime)}
            field.insert(row)
            names.update((group, g) for g in range(model.prime))
    return {name: field.reduce({model.column(*name): 1})[0] for name in sorted(names)}


def normalize(row, prime):
    order = sorted((i, c % prime) for i, c in row.items() if c % prime)
    if not order:
        return ()
    multiplier = pow(order[0][1], -1, prime)
    return tuple((i, c * multiplier % prime) for i, c in order)


def objective(forms, prime):
    buckets = defaultdict(list)
    for group, glyph in forms:
        buckets[group].append((group, glyph))
    result = {}
    for names in buckets.values():
        for a, b in combinations(names, 2):
            difference = forms[a].copy()
            add_scaled(difference, forms[b], -1, prime)
            if not difference:
                return (a, b), None
            result.setdefault(normalize(difference, prime), (a, b))
    return None, result


def projective_line(forms, prime):
    axes = sorted(forms, key=lambda row: (len(row), row))[:16]
    best = 0
    for axis in axes:
        pivot = axis[0][0]
        base = dict(axis)
        buckets = defaultdict(list)
        for row in forms:
            if row == axis:
                continue
            residual = dict(row)
            if residual.get(pivot, 0):
                add_scaled(residual, base, -residual[pivot], prime)
            reduced = normalize(residual, prime)
            assert reduced
            bucket = buckets[reduced]
            bucket.append(row)
            best = max(best, len(bucket) + 1)
            if len(bucket) == prime:
                return [forms[r] for r in (axis, *bucket)], best
    return None, best


def tiny():
    forms = {(0, 0): {}, (0, 1): {0: 1}, (0, 2): {1: 1},
             (0, 3): {0: 1, 1: 1}, (0, 4): {0: 2, 1: 2}}
    collision, differences = objective(forms, 5)
    assert collision is None
    cover, best = projective_line(differences, 5)
    assert len(cover) == best == 6
    for coefficients in product(range(5), repeat=2):
        x = {name: sum(coefficients[i] * c for i, c in row.items()) % 5
             for name, row in forms.items()}
        assert any(x[a] == x[b] for a, b in cover)
    for removed in cover:
        reduced = [edge for edge in cover if edge != removed]
        assert any(all(sum((coefficients[i] * (forms[a].get(i, 0) - forms[b].get(i, 0)))
                           for i in range(2)) % 5 for a, b in reduced)
                   for coefficients in product(range(5), repeat=2))
    return len(cover)


def check_proof(base, groups, reset, signature, proof):
    """Rebuild the site equations from CSV literal prefixes with ascending dense pivots."""
    audit, _ = literal_group(base, groups)
    names = set(audit.current.values())
    counts = Counter(v[1] for v in names if v[0] == 'tagged')
    summed = sorted(g for g, n in counts.items() if n >= PRIME - 1)
    for g in summed:
        names.update(('tagged', g, card) for card in range(PRIME))
    order = sorted(names, reverse=True)
    ids = {site: i for i, site in enumerate(order)}
    ratios = audit.ties_at(signature, reset)
    negatives = audit.action_signs(signature)
    reverse = {i + 1 for i in audit.selected(reset)}
    rows = []
    for i, ratio in enumerate(ratios):
        formula = adjacent_literal(audit, i, ratio, negatives, reverse)
        rows.append([formula.get(col, 0) for col in order])
    for g in summed:
        rows.append([int(name[0] == 'tagged' and name[1] == g) for name in order])
    reduced, pivots = dense_rref(rows, len(order), PRIME)
    free = sorted(set(range(len(order))) - set(pivots))
    forms = {v: {v: 1} for v in free}
    forms.update({v: {i: -row[i] % PRIME for i in free if row[i]} for v, row in zip(pivots, reduced)})
    differences = []
    for (g, a), (h, b) in proof['pairs']:
        assert g == h and a != b
        form = forms[ids['tagged', g, a]].copy()
        add_scaled(form, forms[ids['tagged', h, b]], -1, PRIME)
        differences.append(form)
    if proof['kind'] == 'chart_sum_collision':
        assert differences == [{}]
        return 0
    assert proof['kind'] == 'projective_line' and len(differences) == PRIME + 1
    quotient = {normalize(row, PRIME) for row in differences}
    assert len(quotient) == PRIME + 1 and () not in quotient
    field = Echelon(PRIME)
    for row in differences:
        field.insert(row.copy())
    assert len(field.pivots) == 2
    indices = sorted(field.pivots)
    for u, v in [(1, a) for a in range(PRIME)] + [(0, 1)]:
        assert any((row.get(indices[0], 0) * u + row.get(indices[1], 0) * v) % PRIME == 0
                   for row in differences)
    return PRIME + 1


def main(stage):
    start, wall = process_time(), monotonic()
    if stage == 'audit':
        other, shape, _ = independent_inventory()
        masks, _ = registered(shape)
        prior = load(RESULTS / 'chart_sum_search.json')
        base = Reflected(other.words, erase(other.rows, masks['union']), PRIME)
        allowed = min(12, budget_available())
        checked = verified = 0
        for entry in prior['proofs']:
            if process_time() - start >= allowed:
                break
            checked += check_proof(base, entry['groups'], entry['reset'], entry['signature'], entry)
            verified += 1
        save('chart_sum_audit', {'projective_assignments_checked': checked, 'proofs_replayed': verified,
                                 'source_proofs': len(prior['proofs']),
                                 'replay_cpu_seconds': process_time() - start,
                                 'wall_seconds': monotonic() - wall})
        return
    source, shape = reconstruct()
    masks, _ = registered(shape)
    mask = masks['union']
    if stage == 'controls':
        rng = Random(SEED)
        accepted = 0
        for _ in range(8):
            groups, reset, _, moves, reflected, _ = paired_control(source.words, rng)
            rows = erase(gather_rows(source.words, reflected, moves, PRIME), mask)
            base = Reflected(source.words, rows, PRIME)
            model = Tagged(base, groups)
            trace, _ = literal_group(base, groups)
            signature = trace.signature({a for a, (s, _) in moves.items() if s < 0})
            field = model.system(reset, signature)
            collision, forms = objective(chart_sums(model, field), PRIME)
            assert collision is None and projective_line(forms, PRIME)[0] is None
            accepted += 1
        save('chart_sum_controls', {'supplied_accepted': accepted, 'tiny_projective_directions': tiny(),
                                    'search_cpu_seconds': process_time() - start,
                                    'wall_seconds': monotonic() - wall})
        return
    assert load(RESULTS / 'chart_sum_controls.json')['supplied_accepted'] == 8
    prior = unpacked(load(RESULTS / 'two_union.json')['outcome'])
    base = Reflected(source.words, erase(source.rows, mask), PRIME)
    reps, _ = representatives(len(base.words), tuple(prior['active']))
    covered = {(tuple(groups), orientation, sig) for (groups, orientation), sig, _ in prior['records']}
    selected = []
    for (groups, orientation), (labels, reset) in sorted(reps.items()):
        model = Tagged(base, labels)
        incident = {col for pair in model.alt for row in pair for col in row}
        for sig in range(base.signatures):
            if (groups, orientation, sig) not in covered:
                touched = sum(i in incident for _, i in model.ids)
                selected.append((touched, (groups, orientation), sig, reset, labels))
    assert len(selected) == 416
    proofs, stats = [], Counter()
    for _, key, sig, reset, labels in sorted(selected):
        if process_time() >= start + 158:
            break
        model = Tagged(base, labels)
        field = model.system(reset, sig)
        collision, differences = objective(chart_sums(model, field), PRIME)
        stats['faces'] += 1
        if collision is not None:
            proof = {'kind': 'chart_sum_collision', 'pairs': [collision]}
        else:
            cover, best = projective_line(differences, PRIME)
            stats['largest_line'] = max(stats['largest_line'], best)
            if cover is None:
                continue
            proof = {'kind': 'projective_line', 'pairs': cover}
        stats[proof['kind']] += 1
        proofs.append({**proof, 'representative': key, 'groups': labels, 'reset': reset, 'signature': sig})
    save('chart_sum_search', {'counts': stats, 'proofs': proofs,
                              'search_cpu_seconds': process_time() - start,
                              'wall_seconds': monotonic() - wall})
    print(dict(stats), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'search', 'audit'))
    main(parser.parse_args().stage)
