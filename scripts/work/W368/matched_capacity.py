"""Construct matched synthetic completions under literal atlas protection."""

from collections import Counter, defaultdict
from itertools import combinations, product
import json
import random
import time

import homophones
import replay
import screen


PALETTE = frozenset(range(83))


def protected_map(eyes, atlas):
    covered = {name: {0: glyphs[0]} for name, glyphs in eyes.items()}
    for _, names, coords in atlas:
        for name, (lo, hi) in zip(names, coords):
            covered[name].update({i: eyes[name][i] for i in range(lo, hi)})
    return covered


def constrained_choices(source, at, fixed):
    groups = defaultdict(Counter)
    cells = {i: fixed[at + i] for i in range(len(source)) if at + i in fixed}
    for i, rank in cells.items():
        groups[rank][source[i]] += 1
    cost = sum(sum(t.values()) - max(t.values()) for t in groups.values())
    return groups, cells, cost


def local_assignments(groups, cap=2):
    given = {rank: next(iter(o)) for rank, o in groups.items() if len(o) == 1}
    conflicts = [(rank, candidates) for rank, candidates in groups.items() if len(candidates) > 1]
    for case in product(*(tuple(options) for _, options in conflicts)):
        erased = sum(sum(o.values()) - o[pick] for (_, o), pick in zip(conflicts, case))
        if erased <= cap:
            yield erased, given | {r: pick for (r, _), pick in zip(conflicts, case)}


def allowed_neighbor(glyph, relative, start, fixed):
    return glyph != fixed.get(start + relative - 1) and glyph != fixed.get(start + relative + 1)


def opportunities(source, split, start, fixed, cells, valid):
    a = defaultdict(list)
    b = defaultdict(list)
    for i, token in enumerate(source):
        if i not in cells or valid[cells[i]] == token:
            (a if i < split else b)[token].append(i)
    supported = {}
    for token in sorted(a.keys() & b.keys()):
        for i, j in product(a[token], b[token]):
            if j - i <= 1:
                continue
            capture = {cells[k] for k in (i, j) if k in cells}
            if len(capture) == 2:
                continue
            mark = next(iter(capture), None)
            if mark is not None and not all(allowed_neighbor(mark, k, start, fixed) for k in (i, j) if k not in cells):
                continue
            supported[token] = (i, j, mark)
            break
    return supported


def omission_oracle(source, cut, start, fixed, cells, groups):
    base_cost = 0
    for glyph in set(cells.values()):
        already = [source[i] for i, rank in cells.items() if rank == glyph]
        base_cost += len(already) - max(already.count(token) for token in set(already))
    if base_cost > 2:
        return base_cost, -1
    mixed = [i for i in cells if len(groups[cells[i]]) > 1]
    rank_pool = PALETTE - set(cells.values())
    best = -1
    for budget in range(3):
        for removed in combinations(mixed, budget):
            bound = {}
            for i, glyph in cells.items():
                if i not in removed:
                    token = source[i]
                    if glyph in bound and bound[glyph] != token:
                        break
                    bound[glyph] = token
            else:
                available = []
                for i, token in enumerate(source):
                    if i in removed:
                        available.append(set())
                    elif i in cells:
                        available.append({cells[i]})
                    else:
                        same_class = {g for g in bound if bound[g] == token} | rank_pool
                        available.append({g for g in same_class if allowed_neighbor(g, i, start, fixed)})
                named = {source[i] for i in range(cut) for j in range(cut, len(source))
                         if j > i + 1 and source[i] == source[j] and available[i] & available[j]}
                best = max(best, len(named))
    return base_cost, best


def bound(source, cut, start, fixed, threshold):
    groups, cells, cost = constrained_choices(source, start, fixed)
    best = None
    max_names = -1
    if cost <= 2:
        for n, mapping in local_assignments(groups):
            possible = opportunities(source, cut, start, fixed, cells, mapping)
            max_names = max(max_names, len(possible))
            if len(possible) >= threshold and (best is None or n < best[0]):
                best = n, mapping, possible
    assert omission_oracle(source, cut, start, fixed, cells, groups) == (cost, max_names)
    return {'lower': cost, 'guaranteed_named': max_names, 'plan': best,
            'protected': len(cells), 'free_holdout': sum(i not in cells for i in range(cut, len(source)))}


def local_fill(source, start, protected, viable, threshold, rng):
    _, mapping, possible = viable['plan']
    cells = {i: protected[start + i] for i in range(len(source)) if start + i in protected}
    excluded = set(cells.values()) | {protected.get(start - 1), protected.get(start + len(source))}
    pool = sorted(PALETTE - excluded)
    rng.shuffle(pool)
    support = sorted(possible)[:threshold]
    for token in support:
        i, j, rank = possible[token]
        if rank is None:
            rank = pool.pop()
        for at in (i, j):
            if at in cells:
                assert cells[at] == rank
            cells[at] = rank
        assert mapping.get(rank, token) == token
    for i in range(len(source)):
        if i not in cells:
            cells[i] = pool.pop()
    observed = tuple(cells[i] for i in range(len(source)))
    assert all(a != b for a, b in zip(observed, observed[1:]))
    return observed


def possible_sites(atlas, eyes, source, full_protection):
    output = []
    stats = defaultdict(Counter)
    cache = {}
    for setting in screen.menu(atlas, source):
        rows = [row for row in atlas if setting.row == row[0]]
        fixed = full_protection if full_protection is not None else protected_map(eyes, rows)
        passage_ids = (setting.assignment, setting.assignment ^ 1)
        passages = [source[setting.unit][p][0] for p in passage_ids]
        width = [sum(map(len, lines)) for lines in passages]
        train = [len(lines[0]) + len(lines[1]) for lines in passages]
        threshold = 4 if setting.unit == 'letters' else 2
        targets = [sum(part, ()) for part in passages]
        shift_lo = max(-a for a in setting.starts)
        shift_hi = min(len(eyes[p]) - w - a for p, w, a in zip(setting.panels, width, setting.starts))
        for delta in range(shift_lo, shift_hi + 1):
            counts = stats[setting.unit]
            counts['candidate_settings'] += 1
            counts['candidate_anchor_zero'] += int(delta == 0)
            starts = tuple(a + delta for a in setting.starts)
            legs = []
            for land, (p, at, s, t) in enumerate(zip(setting.panels, starts, targets, train)):
                cache_id = setting.unit, passage_ids[land], p, at, None if full_protection is not None else setting.row
                if cache_id not in cache:
                    cache[cache_id] = bound(s, t, at, fixed[p], threshold)
                legs.append(cache[cache_id])
            if any(leg['plan'] is None for leg in legs):
                continue
            counts['capacity'] += 1
            counts['capacity_anchor_zero'] += int(delta == 0)
            holdout_space = min(leg['free_holdout'] for leg in legs)
            if holdout_space >= 3:
                counts['twin_eligible'] += 1
                counts['twin_eligible_anchor_zero'] += int(delta == 0)
            output.append((setting, delta, legs, holdout_space))
    return output, dict(stats), len(cache)


def corruption(tape, plain, start, train, fixed, rng):
    modified = list(tape)
    touched = set()
    ranks_used = set()
    initial = homophones.assess(plain, modified[start:start + len(plain)], train, 0)[0]
    for target in range(initial + 1, 4):
        moves = [(i, g) for i in range(start + train, start + len(plain)) if i not in fixed and i not in touched
                 for g in sorted(set(modified[start:start + train]) - ranks_used)]
        rng.shuffle(moves)
        for i, g in moves:
            if g in modified[max(0, i - 1):i + 2]:
                continue
            old = modified[i]
            modified[i] = g
            lower = homophones.assess(plain, modified[start:start + len(plain)], train, 0)[0]
            if lower == target:
                ranks_used.add(g)
                touched.add(i)
                break
            modified[i] = old
        else:
            return None, sorted(touched)
    return tuple(modified), sorted(touched)


def synth(eyes, source, protection, setting, shift, plans, rng):
    active = dict(zip(setting.panels, range(2)))
    good = {}
    bad = {}
    truth = {}
    failures = []
    threshold = 4 if setting.unit == 'letters' else 2
    for name in screen.NAMES:
        reserved = dict(protection[name])
        inside = active.get(name)
        if inside is not None:
            start = setting.starts[inside] + shift
            lines = source[setting.unit][inside ^ setting.assignment][0]
            cap = len(lines[0]) + len(lines[1])
            plain = sum(lines, ())
            observed = local_fill(plain, start, reserved, plans[inside], threshold, rng)
            reserved.update({start + i: g for i, g in enumerate(observed)})
        body = []
        for i in range(len(eyes[name])):
            if i in reserved:
                body.append(reserved[i])
            else:
                banned = {body[-1] if body else None, reserved.get(i + 1)}
                body.append(rng.choice(sorted(PALETTE - banned)))
        good[name] = tuple(body)
        if inside is not None:
            bad[name], edits = corruption(body, plain, start, cap, protection[name], rng)
            if bad[name] is None:
                failures.append(name)
                continue
            lower, fit, witness = homophones.replay_chart(plain, good[name][start:start + len(plain)], cap, threshold)
            other, false_call, _ = homophones.replay_chart(plain, bad[name][start:start + len(plain)], cap, threshold)
            assert lower <= fit <= 2 and witness
            assert other == 3 and false_call is None
            truth[name] = {'start': start, 'lower': lower, 'fit': fit, 'adverse_lower': other,
                           'adverse_positions': edits, 'protected': plans[inside]['protected']}
        else:
            bad[name] = good[name]
        for result in (good[name], bad[name]):
            assert all(result[i] == g for i, g in protection[name].items())
            assert all(g != h for g, h in zip(result, result[1:]))
    return good, bad, truth, failures


def run():
    started = time.perf_counter()
    stamp = screen.utc()
    _, _, words, units = replay.source_parts()
    source = replay.reorder(units, [range(len(line)) for line in words])
    eyes, n_physical = replay.rebuild_eyes()
    atlas = replay.atlas_rows(eyes)
    mask = protected_map(eyes, atlas)
    whole, all_stats, checks_all = possible_sites(atlas, eyes, source, mask)
    _, one_stats, checks_one = possible_sites(atlas, eyes, source, None)
    menu_order = {s.key: i for i, s in enumerate(screen.menu(atlas, source))}
    candidates = sorted((row for row in whole if row[3] >= 3), key=lambda r: (
        r[1] != 0, -sum(leg['protected'] for leg in r[2]), abs(r[1]), menu_order[r[0].key], r[1]))
    rng = random.Random(368225972)
    completed = []
    identities = set()
    for setting, shift, plans, _ in candidates:
        real_start = tuple(at + shift for at in setting.starts)
        literal_placement = setting.unit, setting.panels, setting.assignment, real_start
        if literal_placement in identities:
            continue
        identities.add(literal_placement)
        good, bad, truth, failures = synth(eyes, source, mask, setting, shift, plans, rng)
        record = {'setting': setting.key, 'shift': shift, 'nominated': truth, 'construction_caps': failures}
        if not failures:
            record['full_search_positive'] = homophones.evaluate(good, source, atlas, brief=True)['combined']
            record['full_search_adverse'] = homophones.evaluate(bad, source, atlas, brief=True)['combined']
        completed.append(record)
        if len(completed) == 24:
            break
    output = {'started_utc': stamp, 'end_utc': screen.utc(), 'seconds': round(time.perf_counter() - started, 6),
              'physical_triangles': n_physical, 'protected_cells': sum(map(len, mask.values())),
              'full_atlas': all_stats, 'one_core': one_stats, 'binding_checks': [checks_all, checks_one],
              'plants': completed}
    screen.write(screen.RESULTS / 'matched_capacity.json', output)
    print(json.dumps({key: output[key] for key in ('full_atlas', 'one_core', 'seconds', 'binding_checks')}))


if __name__ == '__main__':
    run()
