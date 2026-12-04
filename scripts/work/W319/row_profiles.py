"""Exact repertoire costs for unrestricted row-wise reciprocal permutations."""

import json
import random
import signal
import time
from collections import Counter, defaultdict
from itertools import combinations, permutations

from copies import geometry
from profiles import PALETTES, relabel_packet
from trial import ALPHABET, N_NULLS, RESULTS, SEED, SIZE, ranks, read_eyes, shuffle_packet


def groups(palette, load):
    return (sorted((value for i, value in enumerate(load) if i in palette), reverse=True),
            sorted((value for i, value in enumerate(load) if i not in palette), reverse=True))


def prefix(load):
    totals = [0]
    for value in load:
        totals.append(totals[-1] + value)
    return totals


def coupled_scores(east, west, palette):
    n, k = len(east), len(palette)
    ep, ec = map(prefix, groups(palette, east))
    wp, wc = map(prefix, groups(palette, west))
    best = max(ep[q] + wp[q] + ec[k - q] + wc[k - q] for q in range(max(0, 2 * k - n), k + 1))
    separate = sum(sorted(east, reverse=True)[:k]) + sum(sorted(west, reverse=True)[:k])
    return best, separate


def concave_score(east, west, palette):
    """Independent marginal-gain maximization of the four prefix sums."""
    k = len(palette)
    inside = [sum(pair) for pair in zip(*[sorted((row[i] for i in palette), reverse=True)
                                        for row in (east, west)])]
    outside = [sum(pair) for pair in zip(*[sorted((count for i, count in enumerate(row) if i not in palette),
                                                  reverse=True) for row in (east, west)])]
    minimum = max(0, k - len(outside))
    here = sum(inside[:minimum]) + sum(outside[:k - minimum])
    for q in range(minimum, k):
        gain = inside[q] - outside[k - q - 1]
        if gain <= 0:
            break
        here += gain
    return here


def exact_tiny():
    rng = random.Random(20261203329)
    n = 5
    vertices = tuple(range(n))
    all_tables = tuple(permutations(vertices))
    strengthened = 0
    for _ in range(96):
        k = rng.randrange(1, n + 1)
        palette = set(rng.sample(vertices, k))
        east, west = [rng.choices(range(10), k=n) for _ in range(2)]
        certified, separate = coupled_scores(east, west, palette)
        assert certified == concave_score(east, west, palette)
        candidates = tuple(combinations(vertices, k))
        expected = max(sum(east[i] for i in left) + sum(west[i] for i in right)
                       for left in candidates for right in candidates
                       if len(palette.intersection(left)) == len(palette.intersection(right)))
        actual = max(sum(east[table[i]] for i in palette) + sum(west[i] for i in vertices if table[i] in palette)
                     for table in all_tables)
        assert certified == expected == actual
        assert actual <= separate
        strengthened += actual < separate
    return {'cases': 96, 'inverse_coupling_changes_exact_score': strengthened}


def totals(bodies, packet, row_ids, physical, ranking):
    phases = defaultdict(lambda: [[0] * SIZE, [0] * SIZE])
    ref = defaultdict(Counter)
    for message_index, (body, glyphs) in enumerate(zip(bodies, packet)):
        west = body.name[0] == 'W'
        for position, glyph in enumerate(glyphs):
            ordinal = row_ids[message_index, position][0]
            phases[ordinal][int(west)][ranking[glyph]] += 1
        for position, glyph in enumerate(glyphs):
            ordinal = physical[message_index, position][0]
            ref[ordinal, message_index % 2][ranking[glyph]] += 1
    assert phases == {ordinal: [[ref[ordinal, side][i] for i in range(SIZE)] for side in range(2)]
                      for ordinal in phases}
    return phases


def scores(phases):
    results = []
    for alphabet in PALETTES:
        palette = {i for i, char in enumerate(ALPHABET) if char in alphabet}
        breakdown = []
        for ordinal, (east, west) in sorted(phases.items()):
            total = sum(east) + sum(west)
            reciprocal, separate = coupled_scores(east, west, palette)
            assert reciprocal == concave_score(east, west, palette)
            pooled = sum(sorted((a + b for a, b in zip(east, west)), reverse=True)[:len(palette)])
            breakdown.append({'ordinal': ordinal, 'cells': total, 'side_reciprocal': total - reciprocal,
                              'side_unrelated': total - separate, 'parity': total - pooled})
        sums = {field: sum(row[field] for row in breakdown)
                for field in ('side_reciprocal', 'side_unrelated', 'parity')}
        results.append({'size': len(palette), **sums, 'rows': breakdown})
    return results


def supplied(bodies, row_ids, physical, inventory):
    rng = random.Random(20261203330)
    count = 0
    for p, palette in enumerate(PALETTES):
        allowed = [i for i, char in enumerate(ALPHABET) if char in palette]
        for routing in ('side', 'parity'):
            for _ in range(2):
                maps = {}
                packet = []
                for message_index, body in enumerate(bodies):
                    raw = []
                    for position in range(len(body.glyphs)):
                        ordinal = row_ids[message_index, position][0]
                        if ordinal not in maps:
                            there = rng.sample(range(SIZE), SIZE)
                            maps[ordinal] = there, [there.index(i) for i in range(SIZE)]
                        backwards = body.name.startswith('W') if routing == 'side' else ordinal % 2
                        table = maps[ordinal][int(backwards)]
                        valid = [inventory[table[x]] for x in allowed if not raw or inventory[table[x]] != raw[-1]]
                        raw.append(rng.choice(valid))
                    packet.append(raw)
                report = scores(totals(bodies, packet, row_ids, physical, ranks(inventory)))
                field = 'side_reciprocal' if routing == 'side' else 'parity'
                assert report[p][field] == 0
                count += 1
    return count


def main():
    signal.alarm(300)
    started = time.perf_counter()
    tiny = exact_tiny()
    bodies = read_eyes()
    row_ids, physical = geometry(bodies), geometry(bodies, independent=True)
    assert row_ids == physical
    trial = json.loads((RESULTS / 'trial.json').read_text(encoding='utf-8'))
    prior = json.loads((RESULTS / 'profiles.json').read_text(encoding='utf-8'))
    inventory = trial['inventory']
    plants = supplied(bodies, row_ids, physical, inventory)
    original = [body.glyphs for body in bodies]
    ranking = ranks(inventory)
    eye = scores(totals(bodies, original, row_ids, physical, ranking))
    for original_profile, palette_record in enumerate(eye):
        assert palette_record['side_unrelated'] == prior['eyes'][0]['palettes'][original_profile]['independent_row_groups']
        assert palette_record['parity'] == prior['eyes'][1]['palettes'][original_profile]['independent_row_groups']
    hist_state = random.Random(SEED)
    relabel_state = random.Random(20261203321)
    nulls = []
    for draw in range(N_NULLS):
        shuffled, metadata = shuffle_packet(bodies, hist_state)
        assert all(trial['nulls'][draw][key] == value for key, value in metadata.items())
        relabeled = relabel_packet(bodies, relabel_state)
        changed = sum(a != b for ref, row in zip(original, relabeled) for a, b in zip(ref, row))
        assert prior['nulls'][draw]['relabel_changed'] == changed
        data = {'draw': draw + 1}
        for label, packet in [('histogram', shuffled), ('relabel', relabeled)]:
            results = scores(totals(bodies, packet, row_ids, physical, ranking))
            data[label] = [{key: value for key, value in result.items() if key != 'rows'} for result in results]
        nulls.append(data)
    result = {'command': 'python3 -B scripts/work/W319/row_profiles.py', 'eyes': eye, 'nulls': nulls,
              'supplied_packets': plants, 'tiny': tiny, 'elapsed_seconds': time.perf_counter() - started}
    path = RESULTS / 'row_profiles.json'
    path.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    for palette in eye:
        print({key: value for key, value in palette.items() if key != 'rows'})
    print(tiny)


if __name__ == '__main__':
    main()
