"""Finite free-start and one-gap search for the two fixed Kalevala stanzas."""

from collections import Counter, defaultdict
from itertools import chain, product
import json
from math import prod
import random
import time

import replay
import screen


MODES = ('exact', 'extra', 'missing')


def signature(tape):
    seen = {}
    return tuple(seen.setdefault(item, i) for i, item in enumerate(tape))


def drop(tape, index):
    return tape[:index] + tape[index + 1:]


def inside_doubles(words):
    return sum(a == b for line in words for word in line for a, b in zip(word, word[1:]))


def source_candidates(stanza):
    lines, _ = stanza
    train = len(lines[0]) + len(lines[1])
    source = sum(lines, ())
    widths = {'exact': len(source), 'extra': len(source), 'missing': len(source) - 1}
    patterns = {mode: defaultdict(list) for mode in MODES}
    source_name_count = len(set(source[:train]) & set(source[train:]))
    if source_name_count >= 2:
        for mode in ('exact', 'extra'):
            patterns[mode][signature(source)].append(-1)
    for i in range(1, len(source) - 1):
        viewed = drop(source, i)
        size = train - int(i < train)
        if len(set(viewed[:size]) & set(viewed[size:])) >= 2:
            patterns['missing'][signature(viewed)].append(i)
    return len(source), patterns, widths


def query_index(eyes, widths, wanted=None):
    found = defaultdict(list)
    opportunities = Counter()
    for width in widths:
        for panel in screen.NAMES:
            body = eyes[panel]
            for i in range(len(body) - width + 1):
                window = body[i:i + width]
                sig = signature(window)
                if wanted is None or sig in wanted.get(('fixed', width), ()):
                    found[('fixed', width, sig)].append((panel, i, -1))
                opportunities[('fixed', width)] += 1
            accepts = None if wanted is None else wanted.get(('extra', width), ())
            if accepts is not None and not accepts:
                continue
            for i in range(len(body) - width):
                window = body[i:i + width + 1]
                if accepts is not None and len(set(window)) not in {len(set(s)) + u for s in accepts for u in (0, 1)}:
                    opportunities[('extra', width)] += width - 1
                    continue
                for gap in range(1, width):
                    seq = drop(window, gap)
                    sig = signature(seq)
                    if accepts is None or sig in accepts:
                        found[('extra', width, sig)].append((panel, i, gap))
                opportunities[('extra', width)] += width - 1
    return found, opportunities


def source_only_index(eyes, queries):
    needed = defaultdict(set)
    widths = set()
    for width, patterns, _ in queries:
        widths.update((width, width - 1))
        needed[('fixed', width)].update(patterns['exact'])
        needed[('fixed', width - 1)].update(patterns['missing'])
        needed[('extra', width)].update(patterns['extra'])
    return query_index(eyes, sorted(widths), needed)[0]


def locate(query, index):
    _, patterns, widths = query
    calls = []
    for mode in MODES:
        channel = 'extra' if mode == 'extra' else 'fixed'
        for sig, source_gaps in patterns[mode].items():
            for panel, start, cipher_gap in index.get((channel, widths[mode], sig), ()):
                for source_gap in source_gaps:
                    gap = source_gap if mode == 'missing' else cipher_gap
                    calls.append((panel, start, mode, gap))
    return sorted(calls)


def direct_calls(eyes, stanza):
    lines, _ = stanza
    tokens = sum(lines, ())
    training = len(lines[0]) + len(lines[1])
    calls = []
    for panel, body in eyes.items():
        for mode in MODES:
            width = len(tokens) + (mode == 'extra') - (mode == 'missing')
            for i in range(len(body) - width + 1):
                obs = body[i:i + width]
                gaps = (-1,) if mode == 'exact' else range(1, max(width, len(tokens)) - 1)
                for g in gaps:
                    plain = drop(tokens, g) if mode == 'missing' else tokens
                    ranks = drop(obs, g) if mode == 'extra' else obs
                    cap = training - int(mode == 'missing' and g < training)
                    if len(set(plain[:cap]) & set(plain[cap:])) < 2:
                        continue
                    fwd, inv = {}, {}
                    for p, r in zip(plain, ranks):
                        if (p in fwd and fwd[p] != r) or (r in inv and inv[r] != p):
                            break
                        fwd[p], inv[r] = r, p
                    else:
                        assert tuple(fwd[t] for t in plain) == ranks
                        assert tuple(inv[glyph] for glyph in ranks) == plain
                        calls.append((panel, i, mode, g))
    return sorted(calls)


def count_modes(lengths, n):
    sites = lambda width: sum(max(0, length - width + 1) for length in lengths)
    return {'exact': sites(n), 'extra': (n - 1) * sites(n + 1), 'missing': (n - 2) * sites(n - 1)}


def join(calls, atlas, source):
    edges = []
    matches = []
    by_start = [defaultdict(list), defaultdict(list)]
    for passage, hits in enumerate(calls):
        for name, pos, mode, gap in hits:
            by_start[passage][name].append((pos, mode, gap))
    for (row, panels, positions), mode, phase in product(atlas, ('start', 'flank'), (0, 1)):
        starts = [positions[leg][0] - (len(source[phase ^ leg][0][0]) if mode == 'flank' else 0)
                  for leg in range(2)]
        options = [by_start[phase ^ leg][name] for leg, name in enumerate(panels)]
        for left, right in product(*options):
            if left[0] - starts[0] == right[0] - starts[1]:
                edges.append(panels)
                matches.append((row, phase, mode, left[0] - starts[0], left, right))
    score = screen.pair_score(edges)
    assert score == replay.independent_score(edges)
    arbitrary = sum(a[0] != b[0] for a, b in product(*calls))
    return {'placements': calls, 'matches': matches, 'score': score, 'arbitrary_pair_count': arbitrary}


def marker_core_shuffle(bodies, atlas, rng):
    masks = {name: {0} for name in screen.NAMES}
    for _, panels, coordinates in atlas:
        for name, (a, b) in zip(panels, coordinates):
            masks[name].update(range(a, b))
    results = {}
    attempts = []
    hamming = []
    for name in screen.NAMES:
        seq = bodies[name]
        free = [i for i in range(len(seq)) if i not in masks[name]]
        values = [seq[i] for i in free]
        for attempt in range(1, 10001):
            rng.shuffle(values)
            proposal = list(seq)
            for i, g in zip(free, values):
                proposal[i] = g
            if all(p != q for p, q in zip(proposal, proposal[1:])):
                break
        else:
            raise TimeoutError(f'No admissible scramble of {name} in 10000 attempts')
        assert Counter(proposal) == Counter(seq)
        assert all(proposal[i] == seq[i] for i in masks[name])
        results[name] = tuple(proposal)
        attempts.append(attempt)
        hamming.append(sum(a != b for a, b in zip(proposal, seq)))
    return results, attempts, hamming


def plant_for(i, case, source, rng):
    row, panels, anchors = case
    mode = MODES[i // 8]
    phase = i % 2
    flank = (i // 2) % 2 == 1
    shift = i % 9 - 4
    fixed = {name: {0: 66} for name in screen.NAMES}
    expected = [None, None]
    charts = [None, None]
    for leg, (name, (anchor, _)) in enumerate(zip(panels, anchors)):
        p = leg ^ phase
        lines = source[p][0]
        text = sum(lines, ())
        cap = len(lines[0]) + len(lines[1])
        start = anchor + shift - (len(lines[0]) if flank else 0)
        if mode == 'extra':
            gap = rng.randrange(1, len(text))
        elif mode == 'missing':
            admissible = [j for j in range(1, len(text) - 1)
                          if len(set(drop(text[:cap], j) if j < cap else text[:cap]) &
                                 set(drop(text[cap:], j - cap) if j >= cap else text[cap:])) >= 2]
            gap = rng.choice(admissible)
            text = drop(text, gap)
        else:
            gap = -1
        ranks = screen.glyph_chart(rng, text, 0 if start == 0 else None)
        encrypted = tuple(ranks[t] for t in text)
        if mode == 'extra':
            synthetic = rng.choice([g for g in range(83) if g not in encrypted[gap - 1:gap + 1]])
            encrypted = encrypted[:gap] + (synthetic,) + encrypted[gap:]
        assert 0 < start <= screen.LENGTHS[name] - len(encrypted)
        assert all(a != b for a, b in zip(encrypted, encrypted[1:]))
        fixed[name].update({start + j: g for j, g in enumerate(encrypted)})
        expected[p] = (name, start, mode, gap)
        charts[p] = ranks
    packet = {}
    for name, length in screen.LENGTHS.items():
        tape = []
        for i in range(length):
            if i in fixed[name]:
                tape.append(fixed[name][i])
            else:
                prior = tape[-1] if tape else None
                banned = {fixed[name].get(i + 1), prior}
                tape.append(rng.choice([g for g in range(83) if g not in banned]))
        packet[name] = tuple(tape)
    name, start, mode, _ = expected[1]
    end = start + sum(map(len, source[1][0])) + (mode == 'extra') - (mode == 'missing') - 1
    bad = dict(packet)
    after = list(packet[name])
    banned = set(charts[1].values()) | set(after[end - 1:end + 2])
    after[end] = rng.choice([g for g in range(83) if g not in banned])
    bad[name] = tuple(after)
    assert all(tape[0] == 66 and all(a != b for a, b in zip(tape, tape[1:]))
               for body in (packet, bad) for tape in body.values())
    return packet, bad, expected, (row, phase, 'flank' if flank else 'start', shift)


def run():
    begin = time.perf_counter()
    stamped = screen.utc()
    lines, printed, words, units = replay.source_parts()
    source = replay.reorder(units, [range(len(line)) for line in words])
    atlas_eyes, n_physical = replay.rebuild_eyes()
    atlas = replay.atlas_rows(atlas_eyes)
    assert all(a != b for seq in atlas_eyes.values() for a, b in zip(seq, seq[1:]))
    literal = source['syllables-older']
    original = [source_candidates(stanza) for stanza in literal]
    proof_counts = [inside_doubles(units['letters'][p:p + 4]) for p in (0, 4)]
    assert min(proof_counts) > 2
    n = [sum(map(len, stencil[0])) for by_unit in source.values() for stencil in by_unit]
    opportunities = [count_modes(list(map(len, atlas_eyes.values())), width) for width in n]
    index, _ = query_index(atlas_eyes, range(31, 34))
    found = [locate(candidate, index) for candidate in original]
    assert found == [direct_calls(atlas_eyes, stanza) for stanza in literal]
    result = {'eye': join(found, atlas, literal), 'physical_triangles': n_physical,
              'unit_lengths': n, 'opportunities': opportunities, 'within_word_double_proof': proof_counts}
    main = json.loads((screen.RESULTS / 'primary.json').read_bytes())
    shuffled = []
    for record in main['shuffles'].values():
        other = replay.reorder(units, record['order'])['syllables-older']
        alternatives = [locate(source_candidates(stanza), index) for stanza in other]
        joined = join(alternatives, atlas, other)
        shuffled.append([joined['score'], list(map(len, alternatives))])
    result['source_shuffle'] = shuffled
    rng = random.Random(368225711)
    cal = []
    for i in range(24):
        good, bad, expected, geo = plant_for(i, atlas[i % len(atlas)], literal, rng)
        pair = []
        for j, packet in enumerate((good, bad)):
            lookup = source_only_index(packet, original)
            cases = [locate(candidate, lookup) for candidate in original]
            nominated = [call in result_set for call, result_set in zip(expected, cases)]
            if i in (0, 8, 16):
                assert cases == [direct_calls(packet, stanza) for stanza in literal]
            comparison = join(cases, atlas, literal)
            pair.append({'nominated': nominated, 'score': comparison['score'],
                         'matches': comparison['matches'], 'leg_count': list(map(len, cases))})
        cal.append({'geometry': geo, 'expected': expected, 'results': pair})
    result['plants'] = cal
    rng = random.Random(368225712)
    refs = []
    timeouts = []
    for order in range(199):
        try:
            packet, attempts, hamming = marker_core_shuffle(atlas_eyes, atlas, rng)
        except TimeoutError as failure:
            timeouts.append([order, str(failure)])
            continue
        lookup = source_only_index(packet, original)
        candidate_calls = [locate(candidate, lookup) for candidate in original]
        if order in (0, 1, 198):
            assert candidate_calls == [direct_calls(packet, stanza) for stanza in literal]
        points = join(candidate_calls, atlas, literal)
        refs.append({'score': points['score'], 'leg_count': list(map(len, candidate_calls)),
                     'attempts': attempts, 'hamming': hamming})
    result['structural_shuffle'] = refs
    result['structural_timeouts'] = timeouts
    result['tails'] = {'word': [1 + sum(r[0] >= result['eye']['score'] for r in shuffled), 400],
                       'structural': [1 + sum(r['score'] >= result['eye']['score'] for r in refs), 1 + len(refs)]}
    result['started_utc'] = stamped
    result['end_utc'] = screen.utc()
    result['seconds'] = round(time.perf_counter() - begin, 6)
    screen.write(screen.RESULTS / 'gaps.json', result)
    print(json.dumps({key: result[key] for key in ('eye', 'tails', 'seconds', 'structural_timeouts')}))


if __name__ == '__main__':
    run()
