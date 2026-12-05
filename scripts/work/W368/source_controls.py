"""Exact word-order null and intact-verse control for the W368 protocol."""

from collections import Counter
from functools import lru_cache
from itertools import chain, permutations, product
import json
from math import prod
import random
import time

import partitions
import replay
import screen


@lru_cache(maxsize=None)
def signature(sequence):
    seen = {}
    return tuple(seen.setdefault(item, i) for i, item in enumerate(sequence))


def chart_checks(source, obs, cutoff):
    fwd, inv = {}, {}
    state = []
    for i, (plain, glyph) in enumerate(zip(source, obs), 1):
        if fwd.get(plain, glyph) != glyph or inv.get(glyph, plain) != plain:
            return i > cutoff, False
        fwd[plain], inv[glyph] = glyph, plain
        state.append(i == cutoff)
    return any(state), True


def measures(source, observed, cutoff, threshold):
    s = signature(source)
    c = signature(observed)
    training = s[:cutoff] == c[:cutoff]
    full = s == c
    assert (training, full) == chart_checks(source, observed, cutoff)
    named = len(set(source[:cutoff]) & set(source[cutoff:]))
    return training, full, full and named >= threshold


def create_loci(settings, source, eyes, passage):
    loci = []
    for i, s in enumerate(settings):
        if not s.eligible:
            continue
        side = s.assignment ^ passage
        start = s.starts[side]
        width = sum(map(len, source[s.unit][passage][0]))
        cap = sum(map(len, source[s.unit][passage][0][:2]))
        loci.append((1 << i, s.unit, eyes[s.panels[side]][start:start + width], cap))
    return tuple(loci)


def table_for_passage(p, units, loci, word_nums):
    table = {}
    for phase in product(*(permutations(range(n)) for n in word_nums)):
        tapes = {}
        for name, all_lines in units.items():
            lines = all_lines[4 * p:4 * p + 4]
            tapes[name] = tuple(chain.from_iterable(lines[i][j] for i, order in enumerate(phase) for j in order))
        flags = [0, 0, 0]
        for bit, unit, observed, cutoff in loci:
            threshold = 4 if unit == 'letters' else 2
            for i, permitted in enumerate(measures(tapes[unit], observed, cutoff, threshold)):
                if permitted:
                    flags[i] |= bit
        table[phase] = tuple(flags)
    return table


def mask_to_edges(mask, settings):
    return [s.panels for i, s in enumerate(settings) if mask & (1 << i)]


def exact_orders(settings, source, eyes, units, words, primary):
    route = [table_for_passage(p, units, create_loci(settings, source, eyes, p),
                               list(map(len, words[4 * p:4 * p + 4]))) for p in (0, 1)]
    grouped = [Counter(r.values()) for r in route]

    @lru_cache(maxsize=None)
    def contribution(a, b):
        training, full, qualified = tuple(x & y for x, y in zip(a, b))
        edges = mask_to_edges(qualified, settings)
        score = screen.pair_score(edges)
        assert score == replay.independent_score(edges)
        return bin(training).count('1'), bin(full).count('1'), bin(qualified).count('1'), score

    compressed = Counter()
    for (a, n), (b, m) in product(*(g.items() for g in grouped)):
        compressed[contribution(a, b)] += n * m
    direct = Counter(contribution(a, b) for a, b in product(*(table.values() for table in route)))
    assert compressed == direct
    same = [tuple(tuple(range(len(line))) for line in words[i:i + 4]) for i in (0, 4)]
    observed = contribution(route[0][same[0]], route[1][same[1]])
    expected = primary['eye']
    assert observed[3] == expected['score'] and observed[2] == len(expected['passes'])
    for record in primary['shuffles'].values():
        a, b = [tuple(map(tuple, record['order'][offset:offset + 4])) for offset in (0, 4)]
        scores = contribution(route[0][a], route[1][b])
        picked = route[0][a][2] & route[1][b][2]
        assert [s.key for i, s in enumerate(settings) if picked & (1 << i)] == record['passes']
        assert scores[3] == record['score']
    return {'order_counts': list(map(len, route)), 'unique_mask_triples': list(map(len, grouped)),
            'leg_order_comparisons': sum(len(table) * sum(s.eligible for s in settings) for table in route),
            'order_pairs': prod(map(len, route)), 'original': observed,
            'exact_counts': [dict(pair_training=a, pair_full=b, pair_qualified=c, score=d, count=count)
                             for (a, b, c, d), count in sorted(compressed.items())]}


def metrics(lines):
    prefix = lines[0] + lines[1]
    suffix = lines[2] + lines[3]
    return tuple(map(len, lines)), len(set(prefix)), len(set(prefix) & set(suffix))


def natural_pool(source):
    targets = [metrics(passage[0]) for passage in source['syllables-older']]
    catalog = [[], []]
    runes = replay.W328_REPLAY.rune_source()
    physical = screen.BOOK.read_text(encoding='utf-8-sig').splitlines()
    skip = set(screen.LINE_NUMBERS)
    for rune, rows in runes.items():
        arm = int(rune > 25)
        target_lengths = targets[arm][0]
        parsed = []
        for position, words in rows:
            policies = [tuple(s.upper() for word in words for s, _ in replay.independent_phonology(word, policy))
                        for policy in ('older', 'open')]
            parsed.append((position, policies[0] if policies[0] == policies[1] else ()))
        for i in range(len(rows) - 3):
            pos, syllables = zip(*parsed[i:i + 4])
            if tuple(map(len, syllables)) != target_lengths or metrics(syllables) != targets[arm]:
                continue
            if pos != tuple(range(pos[0], pos[0] + 4)) or skip.intersection(pos):
                continue
            assert all(''.join(tokens) == replay.orthography(physical[n - 1]) for tokens, n in zip(syllables, pos))
            assert all(tuple(s.text.upper() for word in words for s in screen.syllabify(word, 'older')) == line
                       for (_, words), line in zip(rows[i:i + 4], syllables))
            catalog[arm].append((rune, pos[0], syllables))
    assert all(len(group) == len({start for _, start, _ in group}) for group in catalog)
    return targets, catalog


@lru_cache(maxsize=None)
def train_distance(source, observed):
    return partitions.distances(source, observed)[0]


def intact_verse(settings, source, eyes, partitions_report):
    syllables = [s for s in settings if s.eligible and s.unit.startswith('syllables')]
    assert len(syllables) == 72
    targets, catalog = natural_pool(source)
    n, m = map(len, catalog)
    domain = n * m
    rng = random.Random(368225599)
    picks = rng.sample(range(domain), min(399, domain))
    loci = [create_loci(syllables, source, eyes, p) for p in (0, 1)]
    memo = [{}, {}]

    def evaluate(arm, index):
        if index in memo[arm]:
            return memo[arm][index]
        passage = sum(catalog[arm][index][2], ())
        result = []
        for _, _, observed, cap in loci[arm]:
            exact = measures(passage, observed, cap, 2)[2]
            edits = train_distance(signature(passage[:cap]), signature(observed[:cap]))
            result.append((exact, edits))
        memo[arm][index] = result
        return result

    observed = min(sum(leg['injective'] for leg in partitions_report['settings'][s.key]['training']['eyes'])
                   for s in syllables)
    rows = []
    for draw in picks:
        a, b = divmod(draw, m)
        edges = []
        d = 1000
        for s, (fit_a, d_a), (fit_b, d_b) in zip(syllables, evaluate(0, a), evaluate(1, b)):
            if fit_a and fit_b:
                edges.append(s.panels)
            d = min(d, d_a + d_b)
        score = screen.pair_score(edges)
        assert score == replay.independent_score(edges)
        rows.append({'pick': draw, 'sources': [catalog[0][a][:2], catalog[1][b][:2]], 'distance': d, 'score': score})
    return {'source_profiles': targets, 'sizes': [n, m], 'settings': len(syllables),
            'draws': rows, 'original_min_train_omissions': observed,
            'min_distance_tail': [1 + sum(r['distance'] <= observed for r in rows), 1 + len(rows)],
            'distinct_distance_checks': train_distance.cache_info().misses}


def run():
    begin = time.perf_counter()
    stamped = screen.utc()
    _, _, words, units = replay.source_parts()
    source = replay.reorder(units, [range(len(line)) for line in words])
    eyes, n_physical = replay.rebuild_eyes()
    settings = screen.menu(replay.atlas_rows(eyes), source)
    primary = json.loads((screen.RESULTS / 'primary.json').read_bytes())
    distances = json.loads((screen.RESULTS / 'partition_distances.json').read_bytes())
    exact = exact_orders(settings, source, eyes, units, words, primary)
    verses = intact_verse(settings, source, eyes, distances)
    result = {'started_utc': stamped, 'end_utc': screen.utc(), 'seconds': round(time.perf_counter() - begin, 6),
              'physical_triangles': n_physical, 'exact_source_orders': exact, 'natural_verse': verses}
    screen.write(screen.RESULTS / 'source_controls.json', result)
    print(json.dumps({'exact': exact, 'verse_support': verses['sizes'],
                      'verse_draws': len(verses['draws']), 'tail': verses['min_distance_tail'],
                      'seconds': result['seconds']}))


if __name__ == '__main__':
    run()
