"""One-sided literal partition trials with a small position-erasure budget."""

from collections import Counter, defaultdict
from itertools import combinations, product
import json
import random
import time

import gaps
import replay
import screen


MAX_OMISSIONS = 2


def choices(source, seen, training):
    groups = {}
    for i, (token, glyph) in enumerate(zip(source, seen)):
        group = groups.setdefault(glyph, {})
        n, mask = group.get(token, (0, 0))
        group[token] = (n + 1, mask | (1 if i < training else 2))
    return groups


def assess(source, seen, training, minimum, limit=MAX_OMISSIONS):
    groups = choices(source, seen, training)
    lower = sum(sum(n for n, _ in table.values()) - max(n for n, _ in table.values())
                for table in groups.values())
    if lower > limit:
        return lower, None
    known = set()
    collisions = []
    for table in groups.values():
        total = sum(n for n, _ in table.values())
        if len(table) == 1:
            token, (_, locations) = next(iter(table.items()))
            if locations == 3:
                known.add(token)
        else:
            collisions.append(tuple((total - n, token if locations == 3 else None)
                                    for token, (n, locations) in table.items()))
    best = None
    for assigned in product(*collisions):
        count = sum(omitted for omitted, _ in assigned)
        if count <= limit and (best is None or count < best):
            supported = {token for _, token in assigned if token is not None} | known
            if len(supported) >= minimum:
                best = count
    return lower, best


def replay_chart(source, seen, training, minimum, max_edits=2):
    groups = [(glyph, tuple(i for i, g in enumerate(seen) if g == glyph)) for glyph in sorted(set(seen))]
    plain = []
    mixed = []
    lower = 0
    for glyph, indices in groups:
        alternatives = tuple(sorted(set(source[i] for i in indices)))
        claims = tuple((token, tuple(i for i in indices if source[i] != token)) for token in alternatives)
        lower += min(len(omit) for _, omit in claims)
        if len(claims) == 1:
            plain.append((glyph, claims[0]))
        else:
            mixed.append((glyph, claims))
    if lower > max_edits:
        return lower, None, None
    best = None
    witness = None
    for picked in product(*(claims for _, claims in mixed)):
        full = plain + [(glyph, kept) for (glyph, _), kept in zip(mixed, picked)]
        erasures = sorted(i for _, (_, omit) in full for i in omit)
        if len(erasures) > max_edits or (best is not None and len(erasures) >= best):
            continue
        mapping = {g: token for g, (token, _) in full}
        eligible_indices = [i for i in range(len(source)) if i not in erasures]
        observed_learn = {seen[i] for i in eligible_indices if i < training}
        named = {source[i] for i in eligible_indices if i >= training and seen[i] in observed_learn}
        if len(named) < minimum:
            continue
        assert all(mapping[seen[i]] == source[i] for i in eligible_indices)
        assert all(seen[i] in mapping and mapping[seen[i]] != source[i] for i in erasures)
        best = len(erasures)
        witness = {'erased_positions': erasures, 'named_types': sorted(named),
                   'retained_plaintext': [mapping[seen[i]] for i in eligible_indices]}
    return lower, best, witness


def exhaustive_toys():
    tested = 0
    for width in range(2, 6):
        strings = list(product('AB', repeat=width))
        for source, seen, cut in product(strings, strings, range(1, width)):
            outputs = assess(source, seen, cut, 1)
            best = None
            low = width
            for depth in range(width + 1):
                for omitted in combinations(range(width), depth):
                    survivors = [i for i in range(width) if i not in omitted]
                    if any(seen[i] == seen[j] and source[i] != source[j] for i, j in combinations(survivors, 2)):
                        continue
                    low = min(low, depth)
                    named = {source[i] for i in survivors if i >= cut
                             and any(seen[i] == seen[j] for j in survivors if j < cut)}
                    if named and depth <= MAX_OMISSIONS:
                        best = depth if best is None else min(best, depth)
            assert (low, best) == outputs
            tested += 1
    return tested


def leg_scan(bodies, stanza, minimum, audit=False):
    lines, _ = stanza
    source = sum(lines, ())
    cut = len(lines[0]) + len(lines[1])
    length = len(source)
    calls = []
    witnesses = {}
    counts = Counter()
    minima = {}
    for panel in screen.NAMES:
        view = bodies[panel]
        for start in range(len(view) - length + 1):
            window = view[start:start + length]
            lo, named = assess(source, window, cut, minimum)
            if audit:
                a, b, witness = replay_chart(source, window, cut, minimum)
                assert (a, b) == (lo, named)
                if witness:
                    witnesses[f'{panel}/{start}'] = witness
            minima[(panel, start)] = lo
            counts[lo] += 1
            if named is not None:
                calls.append((panel, start, 'erasures', named))
    return calls, counts, minima, witnesses


def lowest_pair(minima, atlas, stanzas):
    best = 1000
    for (_, panels, pos), path, assignment in product(atlas, ('start', 'flank'), (0, 1)):
        starts = [pos[leg][0] - (len(stanzas[leg ^ assignment][0][0]) if path == 'flank' else 0)
                  for leg in range(2)]
        a, b = [minima[leg ^ assignment] for leg in range(2)]
        shift = starts[1] - starts[0]
        for (panel, loc), e_a in a.items():
            if panel == panels[0] and (panels[1], loc + shift) in b:
                best = min(best, e_a + b[(panels[1], loc + shift)])
    return best if best < 1000 else None


def evaluate(bodies, sourced, atlas, audit=False, brief=False):
    record = {}
    candidate_edges = [[], [], []]
    for unit, stanzas in sourced.items():
        minimum = 4 if unit == 'letters' else 2
        the_legs = [leg_scan(bodies, stanza, minimum, audit) for stanza in stanzas]
        unit_results = {'counts': [c for _, c, _, _ in the_legs],
                        'minimum_joint_erasure_without_naming': lowest_pair([m for _, _, m, _ in the_legs], atlas, stanzas)}
        for budget in range(3):
            clipped = [[hit for hit in hits if hit[3] <= budget] for hits, _, _, _ in the_legs]
            joined = gaps.join(clipped, atlas, stanzas)
            unit_results[str(budget)] = {'score': joined['score'], 'qualified_legs': list(map(len, clipped))}
            if not brief:
                unit_results[str(budget)].update(joined)
            names_by_row = {row: panels for row, panels, _ in atlas}
            candidate_edges[budget].extend(names_by_row[match[0]] for match in joined['matches'])
        if audit:
            unit_results['witnesses'] = [w for _, _, _, w in the_legs]
        record[unit] = unit_results
    record['combined'] = [screen.pair_score(edges) for edges in candidate_edges]
    assert record['combined'] == [replay.independent_score(edges) for edges in candidate_edges]
    return record


def mutate(source, encoded, cut, need, threshold, rng):
    tape = list(encoded)
    known = {glyph: token for glyph, token in zip(encoded[:cut], source[:cut])}
    used = set()
    edited = set()
    for count in range(1, need + 1):
        options = [(i, rank) for i in range(cut, len(source)) for rank in known
                   if i not in edited and rank not in used and known[rank] != source[i]]
        rng.shuffle(options)
        for at, rank in options:
            neighbors = tape[max(at - 1, 0):at] + tape[at + 1:at + 2]
            if rank in neighbors:
                continue
            old = tape[at]
            tape[at] = rank
            low, named = assess(source, tape, cut, threshold)
            if low == count and (count == 3 or named == count):
                used.add(rank)
                edited.add(at)
                break
            tape[at] = old
        else:
            raise AssertionError('No certified corruption for the fixed positive or adverse dose')
    return tuple(tape), sorted(edited)


def homophonic_encode(source, cut, rng):
    tokens = sorted(set(source))
    labels = rng.sample(range(83), 2 * len(tokens))
    bank = {t: tuple(labels[2 * i:2 * i + 2]) for i, t in enumerate(tokens)}
    cross = set(source[:cut]) & set(source[cut:])
    seen = []
    visits = Counter()
    for token in source:
        g0, g1 = bank[token]
        if token in cross:
            g = g0 if not seen or seen[-1] != g0 else g1
        else:
            g = bank[token][visits[token] % 2]
            if seen and g == seen[-1]:
                g = g1 if g == g0 else g0
        seen.append(g)
        visits[token] += 1
    assert any(g1 in seen and g2 in seen for g1, g2 in bank.values())
    assert all(a != b for a, b in zip(seen, seen[1:]))
    return tuple(seen)


def make_case(setting, stanzas, dose, rng):
    fixed = {name: {0: 66} for name in screen.NAMES}
    negatives = {}
    details = []
    threshold = 4 if setting.unit == 'letters' else 2
    for i, (name, start) in enumerate(zip(setting.panels, setting.starts)):
        lines = stanzas[setting.assignment ^ i][0]
        source = sum(lines, ())
        cutoff = len(lines[0]) + len(lines[1])
        exact = homophonic_encode(source, cutoff, rng)
        assert assess(source, exact, cutoff, threshold) == (0, 0)
        pos, pos_edits = mutate(source, exact, cutoff, dose, threshold, rng)
        adv, adv_edits = mutate(source, exact, cutoff, 3, threshold, rng)
        fixed[name].update({start + j: rank for j, rank in enumerate(pos)})
        negatives[name] = (start, adv)
        details.append({'name': name, 'start': start, 'positive_edits': pos_edits,
                        'adverse_edits': adv_edits, 'target': exact})
    positive = {}
    adverse = {}
    for name in screen.NAMES:
        tape = []
        for i in range(screen.LENGTHS[name]):
            if i in fixed[name]:
                tape.append(fixed[name][i])
                continue
            previous = tape[-1] if tape else None
            next_fixed = fixed[name].get(i + 1)
            other_fixed = next_fixed
            if name in negatives:
                start, replacement = negatives[name]
                if i + 1 == start:
                    other_fixed = replacement[0]
                if i == start + len(replacement):
                    previous_alt = replacement[-1]
                else:
                    previous_alt = previous
            else:
                previous_alt = previous
            forbid = {previous, previous_alt, next_fixed, other_fixed}
            tape.append(rng.choice([g for g in range(83) if g not in forbid]))
        positive[name] = tuple(tape)
        if name in negatives:
            start, replacement = negatives[name]
            tape[start:start + len(replacement)] = replacement
        adverse[name] = tuple(tape)
        assert tape[0] == positive[name][0] == 66
        assert all(a != b for a, b in zip(tape, tape[1:]))
        assert all(a != b for a, b in zip(positive[name], positive[name][1:]))
    return positive, adverse, details


def run():
    begin = time.perf_counter()
    stamped = screen.utc()
    _, _, words, units = replay.source_parts()
    source = replay.reorder(units, [range(len(line)) for line in words])
    eyes = screen.load_eyes()
    physical, n_physical = replay.rebuild_eyes()
    assert eyes == physical
    atlas = replay.atlas_rows(physical)
    output = {'started_utc': stamped, 'physical_triangles': n_physical, 'toy_tapes': exhaustive_toys(),
              'eye': evaluate(physical, source, atlas, audit=True), 'plants': []}
    rng = random.Random(368225914)
    for unit in source:
        sites = [s for s in screen.menu(atlas, source) if s.unit == unit and s.eligible]
        for i in range(12):
            s, dose = sites[i % len(sites)], i % 3
            pos, neg, details = make_case(s, source[unit], dose, rng)
            evaluations = []
            for k, body in enumerate((pos, neg)):
                site_replay = []
                for leg, (name, start) in enumerate(zip(s.panels, s.starts)):
                    lines = source[unit][leg ^ s.assignment][0]
                    text = sum(lines, ())
                    width = len(text)
                    minimum = 4 if unit == 'letters' else 2
                    cap = len(lines[0]) + len(lines[1])
                    lo, best, witness = replay_chart(text, body[name][start:start + width], cap, minimum)
                    assert lo == (3 if k else dose)
                    site_replay.append({'omissions': lo, 'qualified': best, 'witness': witness})
                report = evaluate(body, source, atlas, brief=True)
                evaluations.append({'nominated': site_replay, 'scores': report['combined']})
            output['plants'].append({'unit': unit, 'site': s.key, 'dose': dose,
                                      'details': details, 'grades': evaluations})
    primary = json.loads((screen.RESULTS / 'primary.json').read_bytes())
    word_shuffles = []
    for record in primary['shuffles'].values():
        ph = replay.reorder(units, record['order'])
        evaluated = evaluate(eyes, ph, atlas, brief=True)
        word_shuffles.append({'score': evaluated['combined'],
                              'qualified_legs': {u: evaluated[u]['2']['qualified_legs'] for u in source}})
    output['word_shuffles'] = word_shuffles
    generator = random.Random(368225915)
    shuffled = []
    timed_out = []
    for i in range(199):
        try:
            body, attempts, hamming = gaps.marker_core_shuffle(eyes, atlas, generator)
        except TimeoutError as failure:
            timed_out.append([i, str(failure)])
            continue
        prof = evaluate(body, source, atlas, brief=True)
        shuffled.append({'score': prof['combined'], 'attempts': attempts, 'hamming': hamming})
    output['structural_shuffles'] = shuffled
    output['shuffle_caps'] = timed_out
    output['tails'] = {'word': [1 + sum(r['score'][2] >= output['eye']['combined'][2] for r in word_shuffles), 400],
                       'structural': [1 + sum(r['score'][2] >= output['eye']['combined'][2] for r in shuffled),
                                      len(shuffled) + 1]}
    output['end_utc'] = screen.utc()
    output['seconds'] = round(time.perf_counter() - begin, 6)
    screen.write(screen.RESULTS / 'homophones.json', output)
    print(json.dumps({key: output[key] for key in ('tails', 'seconds', 'toy_tapes', 'shuffle_caps')}))


if __name__ == '__main__':
    run()
