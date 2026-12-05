"""Quantify case-ending confusability under W368's bounded omissions."""

from collections import defaultdict
from itertools import combinations, product
import json
import random
import time

import endings
import homophones
import replay
import screen


POLICIES = ('free', 'training_fixed', 'training_and_ending_fixed')


def evaluate(source, emitted, cut, immutable, min_names):
    groups = defaultdict(list)
    for i, (p, g) in enumerate(zip(source, emitted)):
        groups[g].append((i, p))
    consistent = []
    collisions = []
    total = 0
    for members in groups.values():
        tokens = {p for _, p in members}
        allowed = {p for i, p in members if i in immutable}
        if len(allowed) > 1:
            return None, None
        if len(tokens) == 1:
            consistent.append(members)
            continue
        choices = [tuple(i for i, p in members if p != proposal) for proposal in sorted(allowed or tokens)]
        collisions.append(choices)
        total += min(map(len, choices))
    if total > 2:
        return None, None
    qualify = None
    witness = None
    for option in product(*collisions):
        dropped = set(i for group in option for i in group)
        if len(dropped) > 2 or (qualify is not None and len(dropped) >= qualify):
            continue
        chart = {emitted[i]: source[i] for i in range(len(source)) if i not in dropped}
        assert all(chart[emitted[i]] == source[i] for i in range(len(source)) if i not in dropped)
        trained = {emitted[i] for i in range(cut) if i not in dropped}
        supported = {source[i] for i in range(cut, len(source)) if i not in dropped and emitted[i] in trained}
        if len(supported) >= min_names:
            qualify = len(dropped)
            witness = {'erased': sorted(dropped), 'named': sorted(supported)}
    return qualify, witness


def explicit_omissions(source, emitted, cut, fixed, minimum):
    both = [(i, j) for j in range(len(source)) for i in range(j)
            if emitted[i] == emitted[j] and source[i] != source[j]]
    movable = sorted(set(i for pair in both for i in pair) - set(fixed))
    for n in range(3):
        for deleted in combinations(movable, n):
            omitted = set(deleted)
            if any(not omitted.intersection(pair) for pair in both):
                continue
            known = {emitted[i] for i in range(cut) if i not in omitted}
            named = {source[i] for i in range(cut, len(source)) if i not in omitted and emitted[i] in known}
            if len(named) >= minimum:
                return n
    return None


def endings_at(label, unit, lines, cut):
    finals = label.split('/')
    glyph_counts = [2, 2] if unit != 'letters' else [len(word) - n for word, n in zip(finals, (6, 4))]
    stops = [cut + len(lines[0]), cut + sum(map(len, lines))]
    return set(i for end, length in zip(stops, glyph_counts) for i in range(end - length, end))


def run():
    started = time.perf_counter()
    stamp = screen.utc()
    d_receipt = json.loads((screen.RESULTS / 'case_endings.json').read_bytes())
    attested = set(d_receipt['attested'])
    _, _, words, units = replay.source_parts()
    source = replay.reorder(units, [range(len(line)) for line in words])
    cases = {unit: {key: tuple(tuple(line) for line in data['true_tail']) for key, data in values['0'].items()}
             for unit, values in d_receipt['arms'].items()}
    rng = random.Random(368226205)
    output = {'started_utc': stamp, 'cases': [], 'attested': sorted(attested)}
    explicit = 0
    for i, row in enumerate(d_receipt['plants']):
        unit, p, truth = (row[k] for k in ('unit', 'training', 'truth'))
        training = source[unit][p][0][:2]
        cutoff = sum(map(len, training))
        tails = cases[unit]
        actual = sum(training + tails[truth], ())
        threshold = 4 if unit == 'letters' else 2
        for chart_law in ('injective-D', 'homophonic-H'):
            emitted = tuple(row['rank_cipher']) if chart_law == 'injective-D' else homophones.homophonic_encode(actual, cutoff, rng)
            chart = dict(zip(emitted, actual))
            assert all(chart[g] == t for t, g in zip(actual, emitted))
            known = set(emitted[:cutoff])
            named = [{'offset': j, 'token': actual[j]} for j in sorted(endings_at(truth, unit, tails[truth], cutoff))
                     if emitted[j] in known]
            results = {}
            for alternative, pair in tails.items():
                if tuple(map(len, pair)) != tuple(map(len, tails[truth])):
                    continue
                plain = sum(training + pair, ())
                prefix = set(range(cutoff))
                suffix = endings_at(alternative, unit, pair, cutoff)
                protected = (set(), prefix, prefix | suffix)
                outcomes = {}
                for policy, locked in zip(POLICIES, protected):
                    result, witness = evaluate(plain, emitted, cutoff, locked, threshold)
                    assert result == explicit_omissions(plain, emitted, cutoff, locked, threshold)
                    explicit += 1
                    if policy == 'free':
                        assert result == homophones.assess(plain, emitted, cutoff, threshold)[1]
                    if alternative == truth:
                        assert result == 0
                    outcomes[policy] = {'omissions': result, 'witness': witness}
                results[alternative] = outcomes
            output['cases'].append({'index': i, 'unit': unit, 'training': p, 'truth': truth, 'law': chart_law,
                                    'recorded_ending_names': named, 'grades': results})
    output['distinct_checks'] = explicit
    output['end_utc'] = screen.utc()
    output['seconds'] = round(time.perf_counter() - started, 6)
    screen.write(screen.RESULTS / 'ending_tolerance.json', output)
    print(json.dumps({key: output[key] for key in ('distinct_checks', 'seconds')}))


if __name__ == '__main__':
    run()
