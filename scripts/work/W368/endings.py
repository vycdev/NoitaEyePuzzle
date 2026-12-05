"""Synthetic identifiability of the attested W368 case-ending variants."""

from collections import defaultdict
from itertools import chain, combinations, product
import json
import random
import re
import time

import replay
import screen


FORM1 = re.compile(r'^\W*Pohjolan (kivimä[a-zåäö]+)\W*$', re.IGNORECASE)
FORM2 = re.compile(r'^\W*vaaran vaskisen (sisä[a-zåäö]+)\W*$', re.IGNORECASE)


def attested_endings():
    gathered = defaultdict(list)
    for rune, lines in replay.W328_REPLAY.rune_source().items():
        for (i, first), (j, second) in zip(lines, lines[1:]):
            if (j == i + 1 and len(first) == 2 and len(second) == 3
                    and first[0] == 'pohjolan' and first[1].startswith('kivimä')
                    and second[:2] == ['vaaran', 'vaskisen'] and second[2].startswith('sisä')):
                gathered[(first[1], second[2])].append((rune, i, j))
    raw = screen.BOOK.read_text(encoding='utf-8-sig').splitlines()
    second_route = defaultdict(list)
    for i, (first, second) in enumerate(zip(raw, raw[1:]), 1):
        a, b = FORM1.fullmatch(first), FORM2.fullmatch(second)
        if a and b:
            second_route[(a[1].lower(), b[1].lower())].append((i, i + 1))
    assert dict(second_route) == {pair: [(a, b) for _, a, b in sites] for pair, sites in gathered.items()}
    return dict(gathered)


def encode_line(words, unit):
    if unit == 'letters':
        return tuple(chain.from_iterable(screen.letters(w) for w in words))
    old = tuple(s.text.upper() for w in words for s in screen.syllabify(w, 'older'))
    new = tuple(s.text.upper() for w in words for s in screen.syllabify(w, 'open'))
    for rule in screen.PARSERS:
        reconstructed = tuple(s.upper() for w in words for s, _ in replay.independent_phonology(w, rule))
        assert reconstructed == old == new
    return old


def make_tail(pair, unit):
    return encode_line(('pohjolan', pair[0]), unit), encode_line(('vaaran', 'vaskisen', pair[1]), unit)


def width(line_pair):
    return tuple(map(len, line_pair))


def classification(training, observed, candidate, true_continuation):
    if width(candidate) != width(true_continuation):
        return {'status': 'width', 'named': 0, 'positions': 0}
    prefix = sum(training, ())
    span = sum(candidate, ())
    whole = prefix + span
    fwd = dict(zip(prefix, observed))
    chart = dict(fwd)
    inv = {g: t for t, g in chart.items()}
    predictions = [(i, fwd[token], observed[len(prefix) + i])
                   for i, token in enumerate(span) if token in fwd]
    named = len(set(prefix) & set(span))
    expected_conflicts = sum(expected != actual for _, expected, actual in predictions)
    conflict = replay.first_conflict(whole, observed, 0)
    for token, g in zip(span, observed[len(prefix):]):
        if (token in chart and chart[token] != g) or (g in inv and inv[g] != token):
            assert conflict is not None
            status = 'forecast' if expected_conflicts else 'partition'
            return {'status': status, 'named': named, 'positions': len(predictions),
                    'conflict': conflict, 'forecast_mismatches': expected_conflicts}
        chart[token], inv[g] = g, token
    assert conflict is None and expected_conflicts == 0
    assert tuple(chart[t] for t in whole) == observed
    assert tuple(inv[g] for g in observed) == whole
    return {'status': 'alias', 'named': named, 'positions': len(predictions), 'chart': chart}


def smallest_discriminator(truth, alternatives, training):
    known = set(sum(training, ()))
    token_diffs = [{truth[i] for i, (p, q) in enumerate(zip(truth, alt)) if p != q}
                   for alt in alternatives]
    assert all(not known.intersection(group) for group in token_diffs)
    changed_positions = [i for i in range(len(truth)) if any(alt[i] != truth[i] for alt in alternatives)]
    choices = sorted(set.union(set(), *token_diffs))
    for n in range(len(choices) + 1):
        solutions = [pick for pick in combinations(choices, n)
                     if all(set(pick).intersection(group) for group in token_diffs)]
        if solutions:
            assert any(all(any(truth[i] != alt[i] for i in ix) for alt in alternatives)
                       for ix in combinations(changed_positions, n))
            assert all(not any(all(any(truth[i] != alt[i] for i in ix) for alt in alternatives)
                               for ix in combinations(changed_positions, k)) for k in range(n))
            return {'size': n, 'all_minimal_type_sets': solutions}
    raise AssertionError('Identical forms should have been deduplicated')


def label_pairs(attested, crossed):
    return {f'{a}/{b}': (a, b) for a, b in crossed}, {f'{a}/{b}' for a, b in attested}


def run():
    begin = time.perf_counter()
    start = screen.utc()
    attested = attested_endings()
    crossed = tuple(product(*(sorted(set(items)) for items in zip(*attested))))
    variants, genuine = label_pairs(attested, crossed)
    _, _, words, tokens = replay.source_parts()
    sources = replay.reorder(tokens, [range(len(line)) for line in words])
    report = {'started_utc': start, 'attested': {f'{a}/{b}': sites for (a, b), sites in attested.items()},
              'arms': {}, 'plants': []}
    rng = random.Random(368225813)
    for unit, stanzas in sources.items():
        tails = {k: make_tail(pair, unit) for k, pair in variants.items()}
        case_arms = {}
        report['arms'][unit] = case_arms
        for p, fixed in enumerate(stanzas):
            training = fixed[0][:2]
            arm = {}
            case_arms[p] = arm
            for true_case, ending in tails.items():
                tokens = sum(training + ending, ())
                observed = replay.representatives(tokens)
                descriptions = {other_case: classification(training, observed, alternative, ending)
                                for other_case, alternative in tails.items()}
                aliases = [other_case for other_case, decision in descriptions.items()
                           if decision['status'] == 'alias' and other_case != true_case]
                for name, alt in tails.items():
                    pattern_match = width(alt) == width(ending) and (
                        replay.representatives(sum(training + alt, ())) == observed)
                    assert (descriptions[name]['status'] == 'alias') == pattern_match
                assert true_case not in aliases
                anchors = smallest_discriminator(sum(ending, ()), [sum(tails[a], ()) for a in aliases], training)
                arm[true_case] = {'true_tail': ending, 'source_width': width(ending), 'aliases': aliases,
                                  'details': descriptions, 'external_anchor': anchors}
        for cases in (sorted(genuine), sorted(set(variants) - genuine)[:3]):
            for choice, p in product(cases, (0, 1)):
                ending = tails[choice]
                training = stanzas[p][0][:2]
                all_tokens = sum(training + ending, ())
                chart = screen.glyph_chart(rng, all_tokens)
                ciphertext = tuple(chart[t] for t in all_tokens)
                checked = {candidate: classification(training, ciphertext, contents, ending)
                           for candidate, contents in tails.items()}
                called = [k for k, decision in checked.items() if decision['status'] == 'alias']
                assert set(called) == {choice, *case_arms[p][choice]['aliases']}
                report['plants'].append({'unit': unit, 'training': p, 'truth': choice,
                                         'rank_cipher': ciphertext, 'aliases': called})
    assert len(report['plants']) == 24
    report['end_utc'] = screen.utc()
    report['seconds'] = round(time.perf_counter() - begin, 6)
    screen.write(screen.RESULTS / 'case_endings.json', report)
    print(json.dumps({'attested': report['attested'], 'plant_count': len(report['plants']),
                      'seconds': report['seconds']}, ensure_ascii=False))


if __name__ == '__main__':
    run()
