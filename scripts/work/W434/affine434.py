"""Verify cuts and census exact affine slopes in the three registered run pairs."""

import argparse
from collections import Counter
from itertools import product
from random import Random
from time import monotonic, process_time

from reflected434 import independent_inventory, reconstruct, retained_columns, erase
from commute_linear import Echelon, add_scaled, find_injective, checkpoint, BudgetReached
from run434 import PRIME, RESULTS, load, registered, save


SEED = 43420261209


def resets(chart, affine, p):
    decks = []
    for slope, cut in affine:
        deck = [None] * p
        for g, x in chart.items():
            deck[(slope * x + cut) % p] = g
        assert sorted(deck) == list(range(p))
        decks.append(tuple(deck))
    return tuple(decks)


def affine_physical(words, decks, moves, p):
    traces, reverse_visits = [], 0
    for word, deck in zip(words, decks):
        state = deck
        reads = []
        for t, action in enumerate(word, 1):
            m, b = moves[action]
            updated = [None] * p
            for site, glyph in enumerate(state):
                updated[(m * site + b) % p] = glyph
            state = updated
            site = 0
            for earlier in reversed(word[:t]):
                slope, cut = moves[earlier]
                site = (site - cut) * pow(slope, -1, p) % p
                reverse_visits += 1
            assert state[0] == deck[site]
            reads.append(state[0])
        traces.append(tuple(reads))
    return tuple(traces), reverse_visits


def controls(words, shape, masks):
    rng = Random(SEED)
    stats = Counter()
    for family, options in (('cut_and_reflection', (1, PRIME - 1)), ('affine', tuple(range(1, PRIME)))):
        for _ in range(8):
            chart = dict(enumerate(rng.sample(range(PRIME), PRIME)))
            reset = [(rng.choice(options), rng.randrange(PRIME)) for _ in words]
            moves = {a: (rng.choice(options), rng.randrange(PRIME)) for a in dict.fromkeys(sum(words, ()))}
            forward, visits = affine_physical(words, resets(chart, reset, PRIME), moves, PRIME)
            stats[family, 'physical_reads'] += sum(map(len, words))
            stats[family, 'reverse_visits'] += visits
            prefixes = []
            for (slope, cut), word in zip(reset, words):
                values = [(slope, cut)]
                for action in word:
                    u, v = moves[action]
                    slope, cut = u * slope % PRIME, (u * cut + v) % PRIME
                    values.append((slope, cut))
                prefixes.append(values)
            for arm, mask in masks.items():
                packet = erase(forward, mask)
                for (p, t, q, u, _), columns in zip(shape[0], shape[3]):
                    a, b = prefixes[p][t]
                    c, d = prefixes[q][u]
                    factor = pow(c, -1, PRIME)
                    m, d = a * factor % PRIME, (b - d) * factor % PRIME
                    for (left, time), (right, end) in columns:
                        x, y = packet[left][time - 1], packet[right][end - 1]
                        if x is None or y is None:
                            continue
                        assert (m * chart[x] + d) % PRIME == chart[y]
                        stats[family, arm] += 1
    assert all(stats[f, 'physical_reads'] == 8216 for f in ('cut_and_reflection', 'affine'))
    return {f'{family}_{arm}': n for (family, arm), n in stats.items()}


def difference_field(pairs, slopes, p):
    """Discard each offset by differencing against the first physical column."""
    field = Echelon(p)
    for edges, m in zip(pairs, slopes):
        (a, b), *tail = edges
        for x, y in tail:
            row = {}
            for g, k in ((y, 1), (b, -1), (x, -m), (a, m)):
                add_scaled(row, {g: 1}, k, p)
            field.insert(row)
    return field


def collision(field, glyphs):
    seen = set()
    for glyph in glyphs:
        form = tuple(sorted(field.reduce({glyph: 1})[0].items()))
        if form in seen:
            return True
        seen.add(form)
    return False


def completion(field, glyphs, p, deadline):
    forms = {g: field.reduce({g: 1})[0] for g in glyphs}
    remaining = set(glyphs)
    peeled = []
    while remaining:
        uses = Counter(v for g in remaining for v in forms[g])
        private = [(g, min(v for v in forms[g] if uses[v] == 1)) for g in sorted(remaining)
                   if any(uses[v] == 1 for v in forms[g])]
        if not private:
            break
        peeled.extend(private)
        remaining.difference_update(g for g, _ in private)
    variables = sorted(set().union(*(forms[g] for g in remaining)))
    rows = [(0,) * (len(variables) + 1)]
    rows.extend((0, *(forms[g].get(v, 0) for v in variables)) for g in sorted(remaining))
    coefficients, _ = find_injective(rows, p, deadline)
    if coefficients is None:
        return None
    assignment = dict(zip(variables, coefficients))

    def at(g):
        return sum(k * assignment.get(v, 0) for v, k in forms[g].items()) % p

    used = {at(g) for g in remaining}
    for g, v in reversed(peeled):
        site = next(x for x in range(p) if x not in used)
        assignment[v] = ((site - at(g)) * pow(forms[g][v], -1, p)) % p
        used.add(site)
    return {g: at(g) for g in glyphs}


def explicit_affine(pairs, slopes, p):
    """Eliminate rows with separate offsets, using reversed glyph pivot order."""
    field = Echelon(p)
    for r, (edges, m) in enumerate(zip(pairs, slopes)):
        for a, b in edges:
            row = {p + r: p - 1}
            row[p - 1 - b] = 1
            row[p - 1 - a] = (row.get(p - 1 - a, 0) - m) % p
            field.insert({key: value for key, value in row.items() if value})
    return field


def check_local(pairs, slopes, witness, p):
    provided = {int(g): site for g, site in witness.items()}
    assert set(provided) == {g for edges in pairs for edge in edges for g in edge}
    assert len(set(provided.values())) == len(provided)
    assert all(0 <= v < p for v in provided.values())
    deck = [None] * p
    for glyph, site in provided.items():
        deck[site] = glyph
    for edges, m in zip(pairs, slopes):
        a, b = edges[0]
        shift = (provided[b] - m * provided[a]) % p
        transported = [None] * p
        for i, g in enumerate(deck):
            transported[(m * i + shift) % p] = g
        for x, y in edges:
            assert transported[provided[y]] == x
    return sum(map(len, pairs))


def census(rows, shape, masks, explanations, deadline, prior=None):
    arms = {}
    for arm, mask in masks.items():
        columns = retained_columns(erase(rows, mask), shape)
        records = []
        for index, explanation in enumerate(explanations):
            subset = explanation['runs']
            pairs = [tuple(columns[r].values()) for r in subset]
            glyphs = sorted({g for edges in pairs for pair in edges for g in pair})
            flags = bytearray()
            local = None
            for slopes in product(range(1, PRIME), repeat=2):
                checkpoint(deadline)
                if prior is None:
                    field = difference_field(pairs, slopes, PRIME)
                    obstructed = collision(field, glyphs)
                    if not obstructed and local is None:
                        try:
                            chart = completion(field, glyphs, PRIME, min(deadline, process_time() + 0.05))
                        except BudgetReached:
                            chart = None
                        if chart is not None:
                            local = {'slopes': slopes, 'chart': chart,
                                     'checked_columns': check_local(pairs, slopes, chart, PRIME)}
                else:
                    field = explicit_affine(pairs, slopes, PRIME)
                    obstructed = collision(field, [PRIME - 1 - g for g in glyphs])
                flags.append(obstructed)
            record = {'runs': subset, 'slopes': len(flags), 'forced_collisions': sum(flags),
                      'unforced': len(flags) - sum(flags), 'columns': list(map(len, pairs))}
            if prior is None:
                # One byte per face, compressed by the textual form of 6,724 flags.
                record['flags'] = ''.join(str(v) for v in flags)
                record['local_witness'] = local
            else:
                saved = prior[arm][index]
                assert saved['flags'] == ''.join(str(v) for v in flags) and saved['runs'] == subset
                record['local_witness'] = saved['local_witness']
                if record['local_witness'] is not None:
                    chart = record['local_witness']
                    assert chart['checked_columns'] == check_local(pairs, chart['slopes'], chart['chart'], PRIME)
            records.append(record)
            print(arm, [r + 1 for r in subset], 'affine slope collisions', sum(flags), '/', len(flags), flush=True)
        arms[arm] = records
    return arms


def main(stage):
    began, wall = process_time(), monotonic()
    if stage == 'search':
        primary, shape = reconstruct()
        masks, explanations = registered(shape)
        qualification = controls(primary.words, shape, masks)
        arms = census(primary.rows, shape, masks, explanations, began + 250)
        result = {'seed': SEED, 'controls': qualification, 'arms': arms,
                  'search_cpu_seconds': process_time() - began}
    else:
        other, shape, _ = independent_inventory()
        masks, explanations = registered(shape)
        prior = load(RESULTS / 'affine_search.json')
        arms = census(other.rows, shape, masks, explanations, began + 180, prior['arms'])
        result = {'arms': arms, 'replay_cpu_seconds': process_time() - began}
    save(f'affine_{stage}', {**result, 'wall_seconds': monotonic() - wall})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('search', 'audit'))
    main(parser.parse_args().stage)
