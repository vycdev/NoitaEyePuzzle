"""Check coupled releases against exhaustive selection and archived conflicts."""
from itertools import combinations
from random import Random

from fs1811_repair import prefix
from fs1815_reader import rank_pins as old_rank, select_release as old_select
from fs1817_reader import rank_units, release_units, select_release, short_scores
from fs1817_run import MISSES, RULE, archived, checkpoint, prior
from ft1578_runtime import awake, pin, read, write
from sp1788_paths import map_forward, pairs


def finite_checks():
    rng = Random(181701)
    for _ in range(512):
        alphabet = rng.randint(1, 5)
        groups = rng.sample(list(range(2 * alphabet)), rng.randint(1, 2 * alphabet))
        cores = [rng.sample(groups, rng.randint(0, len(groups))) for _ in range(rng.randrange(8))]
        tried = [set(rng.sample(groups, rng.randint(0, len(groups)))) for _ in range(rng.randrange(4))]
        cap = rng.randrange(7)
        units = release_units(groups, alphabet)
        expected_units = {(g,) for g in groups} | {
            (g, g + alphabet) for g in groups if g < alphabet and g + alphabet in groups}
        assert set(units) == expected_units
        scores = {unit: rng.randrange(6) for unit in units}
        order = rank_units(scores)
        assert order == sorted(expected_units, key=lambda unit: (-scores[unit], len(unit), unit))
        expected = None
        for size in range(cap + 1):
            for candidate in combinations(order, size):
                opened = {g for unit in candidate for g in unit}
                if all(opened.intersection(core) for core in cores) and not any(b <= opened for b in tried):
                    expected = list(candidate)
                    break
            if expected is not None:
                break
        assert select_release(cores, tried, order, cap) == expected
    return 512


def audit(tag):
    decision = archived(tag)
    data = prior.checked(decision['input'])
    saved = prior.checked(decision['output'])
    old_scores = {int(k): v for k, v in saved['short_scores'].items()}
    cores = [core['groups'] for core in saved['conflicts']]
    supplied, proposal = prefix(data['packet']), data['proposal']
    alphabet, n = data['packet']['a'], data['packet']['n']
    max_equal = data['rule']['max_equal_moves']
    scores = short_scores(supplied, proposal, old_scores, max_equal)
    assert {g: scores[(g,)] for g in old_scores} == old_scores

    moves = map_forward(proposal['T'])
    sites = proposal['sites']
    expected = dict.fromkeys(scores, 0)
    seen = set()
    for x, y, t, u, equal, _, path in pairs(supplied):
        if len(path) > 1 and (not equal or len(path) > max_equal):
            continue
        relation = (x, y, t % n, u % n, path, equal)
        if relation in seen:
            continue
        seen.add(relation)
        card = (sites[x] + t) % n
        for row, clock, direction in path:
            card = (int(moves[int(direction == 1), row, (card - clock) % n]) + clock) % n
        if (card == (sites[y] + u) % n) != equal:
            for unit in expected:
                if any(g in (alphabet + x, alphabet + y) or any(g == r for r, _, _ in path) for g in unit):
                    expected[unit] += 1
    assert expected == scores

    retried = []
    core_count = 0
    order = rank_units(scores)
    for candidate in saved['candidates']:
        old_order, _ = old_rank(old_scores, cores[:core_count], old_scores)
        assert old_order == candidate['priority']
        assert sorted(old_select(cores[:core_count], retried, old_order, 6)) == candidate['released']
        if candidate['verdict'] is False:
            core_count += 1
        elif candidate.get('full_verdict') is not None or candidate.get('full_cpu_seconds'):
            retried.append(candidate['released'])
    assert core_count == len(cores)
    old_order, support = old_rank(old_scores, cores, old_scores)
    paths = dict(initial=select_release(cores[:1], [], order, 6),
                 all=select_release(cores, [], order, 6))
    wrong = [26, alphabet + 26] if tag == 'open-fi1' else [4]
    return dict(cores=cores, old_releases=[x['released'] for x in saved['candidates']],
                old_candidates=len(saved['candidates']),
                old_next_on_all=old_select(cores, retried, old_order, 6),
                historical_wrong_pin_ranks={g: dict(combined=1 + old_order.index(g), hits=support[g],
                                                   short_score=old_scores[g]) for g in wrong},
                wrong_pins_hit_all=all(set(wrong).intersection(core) for core in cores),
                new_first=paths, scores=[dict(pins=u, score=scores[u]) for u in order],
                distinct_short_paths=len(seen), input=decision['input'], archived_output=decision['output'])


def run(end):
    checks = finite_checks()
    cases = {tag: audit(tag) for tag in MISSES}
    assert awake() < end
    rule = read(prior.RULE)
    del rule['stage2_case_order']
    rule.update(status='FROZEN_BEFORE_RERUN',
                releases='Start all pinned. A unit is any single guessed pin, or both guessed pins for one letter '
                         'when its move row and settled site are both pinned. Fixed or already free entries do not '
                         'add units. Choose the fewest units whose union hits every accumulated exact conflict. '
                         'At equal size prefer the lexicographically first unit ranks. Rank by descending short-path '
                         'score, then singles before pairs, then ascending pin tuple. Count each unit as one change. '
                         'Recompute after each exact conflict. Follow the inherited blocking rule on unions of pins '
                         'after noncontradictory attempts without a full key. At most six alternatives follow the '
                         'all-pinned attempt, each of at most six units.',
                short_path_score=rule['short_path_score'] + ' A coupled unit counts the union of its two pins’ paths, '
                                 'once per relation. Conflict frequency contributes no tie-break weight.',
                gate='Stage 2 requires 4/4 qualifying regression reads and a proved-keyless shuffle. Stage 3 '
                     'requires at least 3/4 fresh opened reads and a proved-keyless shuffle. Stage 4 is '
                     'development evidence only. None authorizes actual Eyes input.',
                regression_order=['open-fi1', 'open-en1', 'open-en0', 'hold-en-3', 'shuffle-en'])
    write(RULE, rule)
    checkpoint('STAGE1', status='PASS', rule=pin(RULE), finite_oracle_cases=checks, cases=cases,
               diagnosis='The historical release search treated the two pins as separate changes and preferred '
                         'conflict frequency at equal set size. Site 26 never ranked high enough to enter the '
                         'six tried alternatives. The rule was implemented as written.' )
