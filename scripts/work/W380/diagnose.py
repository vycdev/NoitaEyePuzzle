"""Check admission bias and the supplied-names whole-text ranking ceiling."""

import argparse
from collections import Counter
from math import fsum
from pathlib import Path
import sys
import time

from method import (
    ALPHABET, BULK, FRAME, GENRE, LENGTHS, NOTE, RESULTS, ROOT, SIZE, catalogue, check, cpu,
    hidden_names, historical, load, physical, pin, prose_splits, rng, selection, sha, training_text, undertake,
)
from design import plant
from common import TOL
from packets import bodies, dump
from replay import Literal
from score import Tetragrams

sys.path.insert(0, str(ROOT / 'scripts/work'))
from W380.run import checked, manifest, open_manifest, save, write_manifest
from W380.oracle import source_sampler

CONDITIONS = ('full', 'shuffled', *(f'without-{b + 1}' for b in range(len(LENGTHS))))


def admission():
    start = time.monotonic()
    fresh_path = RESULTS / 'oracle_fresh.json'
    primary = load(RESULTS / 'primary.json')
    fresh = load(fresh_path)
    work_to_date = {r['packet']: r['cpu'] for r in load(RESULTS / 'tiling.json')['rows'] if r['cohort'] == 'full'}
    frozen = freeze('admission', fresh=fresh_path, tiling=RESULTS / 'tiling.json')
    left, right = (source_sampler(primary, independent) for independent in (False, True))
    executable = ROOT / load(manifest('freeze'))['tools']['absolute']['path']
    encoder = historical()
    names = hidden_names(training_text(), ALPHABET)
    rows = []
    for previous in fresh['rows']:
        packet = previous['packet']
        places, text = left.draw(LENGTHS, rng('windows', GENRE, packet))
        assert (places, text) == right.draw(LENGTHS, rng('windows', GENRE, packet))
        row = dict(packet=packet, status=previous['status'], cpu=work_to_date[packet])
        rows.append(row)
        if row['status'] != 'verified':
            continue

        def work(deadline):
            key, ring, truth, cipher, hidden = plant(encoder, text, names, GENRE, packet)
            _, witnesses = catalogue(executable, key, ring, cipher, truth, hidden, names, encoder, deadline)
            assert sha(b''.join(sorted(witnesses))) == previous['catalogue_sha256']
            case = selection(witnesses, hidden, packet, deadline)
            replay = selection(witnesses, hidden, packet, deadline, independent=True)
            assert case == replay
            group = next((len(vectors) for vectors in case['groups'] if truth in vectors), 0)
            return dict(available_groups=-case['rank'][0], anchor_exact=case['anchor'] == truth,
                        truth_up_to_ten=group > 0, truth_ten=group > 0 and len(case['groups']) == SIZE,
                        generating_group_size=group, catalogue_size=len(witnesses),
                        pair_oracle_exact=previous['geometry']['alias_minimum'] == 1)

        outcome = undertake(row, 'admission', work)
        if outcome is not None:
            row['admission'] = outcome
        print('admission', packet, row['status'], round(row['cpu']['admission'], 2), flush=True)
    dump(RESULTS / 'admission.json', dict(rows=rows, freeze=frozen, wall_seconds=time.monotonic()-start))


def freeze(stage, **files):
    protocol = BULK / f'{stage}_protocol.md'
    protocol.write_bytes(NOTE.read_bytes())
    return write_manifest(f'{stage}_freeze', script=pin(Path(__file__)), protocol=pin(protocol),
                          **{k: pin(path) for k, path in files.items()})


def text_models(independent=False):
    kal = training_text(independent)
    available = [text for _, _, text in prose_splits(independent)['train']]
    need = sum(len(text) - 3 for text in kal)
    grimm = []
    for text in available:
        take = min(need, max(0, len(text) - 3))
        if take:
            grimm.append(text[:take + 3])
            need -= take
        if not need:
            break
    assert need == 0
    assert sum(len(piece) - 3 for piece in grimm) == 153_436
    kind = Literal if independent else lambda text: Tetragrams(text, ALPHABET)
    return {name: kind(text) for name, text in [('Kalevala', kal), ('Grimm', grimm)]}


def segments(item, number, candidate=None):
    names = bytes(n if n >= 0 else 255 for n in item['chart'])
    translation = names.ljust(256, bytes([255]))
    per_body = []
    for b, width in enumerate(LENGTHS):
        order = list(range(width))
        rng(f'whole-shuffle-{b}', GENRE, number).shuffle(order)
        per_body.append(order)
    for vector in item['vectors'] if candidate is None else [candidate]:
        named = bytes.fromhex(vector).translate(translation)
        rows = list(bodies(named))
        assert all(0 <= n < len(ALPHABET) for n in named)
        yield rows, [bytes(row[i] for i in order) for row, order in zip(rows, per_body)]


def conditional_scores(item, packet, models, deadline, anchor=None):
    length_counts = [n - 3 for n in LENGTHS]
    total = sum(length_counts)
    report = {name: {arm: [] for arm in CONDITIONS} for name in models}
    if anchor is not None:
        reference, shuffled = next(segments(item, packet, anchor))
        references = [[Counter(grams(row)) for row in rows] for rows in (reference, shuffled)]
        baseline = {name: [[fsum(n * model.weight(text(key)) for key, n in by_body.items()) for by_body in group]
                           for group in references] for name, model in models.items()}
    else:
        cache = {name: {} for name in models}
    for index, (natural, shuffled) in enumerate(segments(item, packet)):
        if index % 8 == 0:
            check(deadline)
        for name, model in models.items():
            outer = []
            for k, rows in enumerate((natural, shuffled)):
                terms = []
                for b, body in enumerate(rows):
                    if anchor is None:
                        if body not in cache[name]:
                            cache[name][body] = fsum(model.log(key) for key in grams(body))
                        terms.append(cache[name][body])
                    else:
                        delta = Counter(grams(body))
                        delta.subtract(references[k][b])
                        terms.append(baseline[name][k][b] + fsum(
                            count * model.weight(text(key)) for key, count in delta.items() if count))
                outer.append(terms)
            natural_tot = fsum(outer[0])
            scores = [natural_tot / total, fsum(outer[1]) / total]
            scores.extend((natural_tot - weight) / (total - n) for weight, n in zip(outer[0], length_counts))
            for arm, value in zip(CONDITIONS, scores):
                report[name][arm].append(value)
    return {book: {arm: dict(values=values, intact=pick(values, range(len(values))),
                             representative=pick(values, item['representatives']))
                   for arm, values in cards.items()} for book, cards in report.items()}


def grams(body):
    return (body[i:i + 4] for i in range(len(body) - 3))


def text(gram):
    return ''.join(ALPHABET[x] for x in gram)


def pick(values, indices):
    top = max(values[i] for i in indices)
    return sorted(i for i in indices if top - values[i] <= TOL)


def open_known():
    prepared = load(manifest('disclosures'))
    evaluator = open_manifest('evaluator', prepared['evaluator_commitment'])
    return prepared['inputs'], evaluator['answers']


def whole_score():
    start = time.monotonic()
    prior = RESULTS / 'tiling.json'
    frozen = freeze('whole', tiling=prior, dose=RESULTS / 'dose.json')
    inputs, answers = open_known()
    models = text_models()
    rows, records = [], {}
    for previous in load(prior)['rows']:
        if previous['cohort'] != 'carried':
            continue
        row = dict(packet=previous['packet'], cpu=previous['cpu'], status=previous['status'])
        rows.append(row)
        key = str(row['packet'])
        item = checked(inputs[key])
        item['chart'] = checked(answers[key])['ring']['lambda_']
        score = undertake(row, 'whole_score', lambda limit: conditional_scores(item, row['packet'], models, limit))
        if score is not None:
            records[key] = save(row['packet'], 'whole', dict(chart=item['chart'], scores=score))
        print('whole score', key, row['status'], round(row['cpu']['whole_score'], 3), flush=True)
    print(write_manifest('whole_sealed', freeze=frozen, rows=rows, forecasts=records,
                         wall_seconds=time.monotonic()-start)['sha256'], flush=True)


def whole_audit(digest):
    start = time.monotonic()
    score = open_manifest('whole_sealed', digest)
    assert checked(score['freeze'])['script'] == pin(Path(__file__))
    inputs, answers = open_known()
    models = text_models(independent=True)
    rows = score['rows']
    for row in rows:
        key = str(row['packet'])
        if key not in score['forecasts']:
            continue
        packet = checked(inputs[key])
        answer = checked(answers[key])
        saved = checked(score['forecasts'][key])
        packet['chart'] = saved['chart']
        assert packet['chart'] == answer['ring']['lambda_']
        true = packet['vectors'].index(answer['truth'])

        def work(deadline):
            independent = conditional_scores(packet, row['packet'], models, deadline, anchor=answer['anchor'])
            winners = set()
            result = {}
            maximum = 0
            for book, scores in saved['scores'].items():
                result[book] = {}
                for label in CONDITIONS:
                    old, new = scores[label], independent[book][label]
                    maximum = max(maximum, max(abs(x - y) for x, y in zip(old['values'], new['values'])))
                    result[book][label] = {}
                    for menu in ('intact', 'representative'):
                        assert old[menu] == new[menu]
                        result[book][label][menu] = dict(exact=old[menu] == [true], truth_in_tie=true in old[menu],
                                                        winner_count=len(old[menu]))
                        winners.update(old[menu])
            assert maximum < TOL
            cipher = [[FRAME, *body] for body in answer['cipher']]
            for i in sorted(winners):
                assert physical(answer['key'], answer['ring'], bytes.fromhex(packet['vectors'][i]),
                                answer['retained_witnesses'][i]) == cipher
            return dict(grade=result, max_error=maximum, replayed=len(winners), score_entries=2 * len(CONDITIONS) * len(packet['vectors']))

        result = undertake(row, 'whole_replay', work)
        if result is not None:
            row['whole'] = result
        print('whole replay', key, row['status'], round(row['cpu']['whole_replay'], 2), flush=True)
    dump(RESULTS / 'whole.json', dict(rows=rows, seal=pin(manifest('whole_sealed')),
                                    score_wall_seconds=score['wall_seconds'], replay_wall_seconds=time.monotonic()-start))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['admission', 'whole-score', 'whole-audit'])
    parser.add_argument('digest', nargs='?')
    args = parser.parse_args()
    if args.stage == 'admission':
        admission()
    elif args.stage == 'whole-score':
        whole_score()
    elif args.digest:
        whole_audit(args.digest)
    else:
        parser.error('whole score seal digest required')
