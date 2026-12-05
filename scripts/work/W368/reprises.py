"""Finite expansion to actual printed reprises of the W368 held-out lines."""

from collections import Counter, defaultdict
import hashlib
from itertools import chain, product
import json
import random
import time

import endings
import replay
import screen


CASES = ('kivimäkehen/sisähän', 'kivimäestä/sisästä', 'kivimäessä/sisässä')


def tokenize(line, unit):
    if unit == 'letters':
        return tuple(screen.letters(w) for w in line)
    rule = unit.removeprefix('syllables-')
    out = tuple(tuple(s.text.upper() for s in screen.syllabify(w, rule)) for w in line)
    direct = tuple(tuple(s.upper() for s, _ in replay.independent_phonology(w, rule)) for w in line)
    assert out == direct
    return out


def read_reprises():
    forms = endings.attested_endings()
    runes = replay.W328_REPLAY.rune_source()
    raw = screen.BOOK.read_bytes().decode('utf-8-sig').splitlines()
    profiles = {}
    exclusions = []
    for (a, b), sites in forms.items():
        key = f'{a}/{b}'
        for rune, first, last in sites:
            index = dict(runes[rune])
            lines = tuple(index.get(i) for i in range(first - 2, last + 1))
            if not all(lines):
                exclusions.append((key, rune, first, 'nonconsecutive'))
                continue
            printed = raw[first - 3:last]
            assert all(replay.orthography(' '.join(w)) == replay.orthography(line)
                       for w, line in zip(lines, printed))
            units = {unit: tuple(tokenize(line, unit) for line in lines)
                     for unit in ('letters', 'syllables-older', 'syllables-open')}
            assert len(printed) == 4
            profiles[first] = {'case': key, 'rune': rune, 'printed': [line.strip() for line in printed], 'units': units,
                               'widths': tuple(map(len, lines))}
    policies = ['letters', 'syllables-older']
    if any(v['units']['syllables-older'] != v['units']['syllables-open'] for v in profiles.values()):
        policies.append('syllables-open')
    return profiles, exclusions, policies


def flatten(parts, order=None):
    if order is not None:
        lines = [tuple(line[i] for i in perm) for line, perm in zip(parts, order)]
    else:
        lines = parts
    return (tuple(tuple(chain.from_iterable(line)) for line in lines), tuple(len(line[-1]) for line in lines))


def groups_by_arm(profiles, policies):
    groups = {unit: defaultdict(dict) for unit in policies}
    for origin, obj in profiles.items():
        for unit in policies:
            stem = groups[unit][obj['case']]
            lines = flatten(obj['units'][unit])[0]
            stem.setdefault(lines, []).append(origin)
    return {unit: {case: sorted(g.values()) for case, g in case_maps.items()}
            for unit, case_maps in groups.items()}


def origins_menu(profiles, units):
    groups = groups_by_arm(profiles, units)
    result = []
    pair_types = ((0, 1), (0, 2), (2, 1))
    for unit, by_case in groups.items():
        for a, b in pair_types:
            batch = list(product(by_case[CASES[a]], by_case[CASES[b]]))
            for origins_a, origins_b in batch:
                origin_a, origin_b = origins_a[0], origins_b[0]
                result.append((unit, origin_a, origin_b, a == 0 and b == 1))
    return result, groups


def get_source(profiles, arm, orders=None):
    unit, a, b, _ = arm
    return {unit: tuple(flatten(profiles[i]['units'][unit], None if orders is None else orders[i])
                       for i in (a, b))}


def profile_train(bodies, geometry, source, table):
    runs = []
    for setting in geometry:
        if not setting.eligible:
            runs.append(None)
            continue
        letters = source[setting.unit]
        items = [letters[leg ^ setting.assignment] for leg in range(2)]
        local = []
        for (name, start, (lines, _)) in zip(setting.panels, setting.starts, items):
            identity = (name, start, *lines[:2])
            if identity not in table:
                table[identity] = screen.learn(bodies[name], start, lines)
            local.append(dict(table[identity]))
        for i, (run, start, (lines, widths)) in enumerate(zip(local, setting.starts, items)):
            if 'chart' in run:
                other = local[i ^ 1].get('chart', {})
                run['forecasts'] = [[line, pos, token, run['chart'][token], other.get(token), ending]
                                    for line, pos, token, ending in screen.heldout(lines, widths, start)
                                    if token in run['chart']]
        runs.append(local)
    return runs


def source_core(s, source):
    a, b = [sum(source[s.unit][i ^ s.assignment][0], ()) for i in range(2)]
    windows = [v[lo - start:hi - start] for v, (lo, hi), start in zip((a, b), s.core, s.starts)]
    common = min(map(len, windows))
    x, y = [v[:common] for v in windows]
    return replay.representatives(x) == replay.representatives(y)


def stages_for(eyes, atlas, profiles, arms):
    staged = []
    cache = {}
    for arm in arms:
        source = get_source(profiles, arm)
        menu = screen.menu(atlas, source)
        runs = profile_train(eyes, menu, source, cache)
        staged.append((arm, source, menu, runs))
    return staged


def eye_grading(eyes, staged, seal):
    record = []
    edges = []
    assert hashlib.sha256(screen.json_bytes([runs for _, _, _, runs in staged])).hexdigest() == seal
    for arm, source, menu, runs in staged:
        stages = Counter()
        labels = []
        bare = [(s.key, s.panels, s.core) for s in menu]
        earlier_profile, _, _ = replay.oracle(eyes, bare, source)
        for setting, data, earlier_result in zip(menu, runs, earlier_profile):
            grade = screen.grade_setting(setting, data, eyes, source)
            if data is not None:
                assert data == screen.train_setting(setting, eyes, source)
                stages['eligible'] += 1
                stages['one_leg_train'] += sum('chart' in x for x in data)
                if source_core(setting, source):
                    stages['source_core_compatible'] += 1
                if all('chart' in d for d in data):
                    stages['both_train'] += 1
            code = {'bounds': 'B', 'train': 'T', 'forecast': 'F', 'extension': 'X', 'support': 'S', 'pass': 'P'}
            assert code[grade['status']] == earlier_result
            stages[grade['status']] += 1
            if grade['status'] == 'pass':
                edges.append(setting.panels)
                labels.append({'placement': setting.key, 'panels': setting.panels,
                               'starts': setting.starts, 'training': data, 'grade': grade})
        record.append({'arm': arm, 'counts': dict(stages), 'profile': earlier_profile, 'matches': labels})
    assert screen.pair_score(edges) == replay.independent_score(edges)
    return record, screen.pair_score(edges)


def random_orders(profiles, rng):
    shuffled = {}
    for origin, profile in profiles.items():
        line_orders = [list(range(n)) for n in profile['widths']]
        for line in line_orders:
            rng.shuffle(line)
        shuffled[origin] = line_orders
    return shuffled


def word_nulls(eyes, profiles, staged):
    rng = random.Random(368226103)
    tape = []
    for _ in range(399):
        orders = random_orders(profiles, rng)
        cache = {}
        edges = []
        train = 0
        for arm, _, menu, _ in staged:
            rendered = get_source(profiles, arm, orders)
            runs = profile_train(eyes, menu, rendered, cache)
            for setting, outcome in zip(menu, runs):
                if outcome is None or any('chart' not in d for d in outcome):
                    continue
                train += 1
                grade = screen.grade_setting(setting, outcome, eyes, rendered)
                if grade['status'] == 'pass':
                    edges.append(setting.panels)
        score = screen.pair_score(edges)
        assert score == replay.independent_score(edges)
        tape.append({'orders': orders, 'training': train, 'score': score})
    return tape


def run():
    t0 = time.perf_counter()
    began = screen.utc()
    profiles, exclusions, policies = read_reprises()
    arms, groups = origins_menu(profiles, policies)
    eyes, n_physical = replay.rebuild_eyes()
    atlas = replay.atlas_rows(eyes)
    staged = stages_for(eyes, atlas, profiles, arms)
    training_seal = hashlib.sha256(screen.json_bytes([runs for _, _, _, runs in staged])).hexdigest()
    screen.write(screen.GENERATED / 'reprise_training_seal.json', {'time_utc': screen.utc(), 'sha256': training_seal})
    eye, score = eye_grading(eyes, staged, training_seal)
    nulls = word_nulls(eyes, profiles, staged)
    inclusive = 1 + sum(r['score'] >= score for r in nulls)
    result = {'started_utc': began, 'end_utc': screen.utc(), 'seconds': round(time.perf_counter() - t0, 6),
              'physical_triangles': n_physical, 'profiles': profiles, 'policies': policies,
              'groups': groups, 'exclusions': exclusions, 'train_sha256': training_seal, 'main': eye,
              'score': score, 'nulls': nulls, 'inclusive_tail': [inclusive, 400]}
    screen.write(screen.RESULTS / 'reprises.json', result)
    print(json.dumps({'arms': len(arms), 'settings': sum(len(e['profile']) for e in eye),
                      'eligible': sum(e['counts'].get('eligible', 0) for e in eye),
                      'full': sum(e['counts'].get('pass', 0) for e in eye), 'score': score,
                      'tail': result['inclusive_tail'], 'seconds': result['seconds']}))


if __name__ == '__main__':
    run()
