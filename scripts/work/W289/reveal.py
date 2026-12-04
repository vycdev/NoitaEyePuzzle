"""Open the committed W289 answers after independent replay of the seal."""

import argparse
from collections import Counter
from hashlib import sha256
from random import Random
from time import process_time

from protocol import BULK, DOSES, FIT, HELD, P, RESULTS, ROOT, charts, pin, read_json, write_json
from independent_replay import symbolic_plant

SEED = 20261204289
LEGAL = ('sum_cube', 'cube_sum', 'cube_linear')
TRADE = ROOT / 'results/work/W130/trade_cover.json'


def verify_disclosures(public, answers):
    rng = Random(SEED)
    groups = []
    for i in range(24):
        axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
        permutations = tuple(rng.sample(range(P), P) for _ in range(3))
        swap = sorted(rng.sample(range(P), 2))
        laws = [LEGAL[i // 8], 'higher', 'cyclic']
        groups.append([(law, swap, symbolic_plant(law, axes, permutations, P)) for law in laws])
    trade_cells = read_json(TRADE)['trade']
    parent = [[(x + y) % P for y in range(P)] for x in range(P)]
    kinds = ('disjoint', 'held_only', 'fit_contact')
    fit = set(FIT)
    held = set(HELD)
    translated = {}
    for dx in range(P):
        for dy in range(P):
            offset = {((a + dx) % P, (b + dy) % P): (c + dx + dy) % P for a, b, c in trade_cells}
            fit_hit = len(fit & offset.keys())
            held_hit = len(held & offset.keys())
            kind = kinds[2] if fit_hit else kinds[1] if held_hit else kinds[0]
            translated.setdefault(kind, (dx, dy, offset))
    for kind in kinds:
        _, _, offset = translated[kind]
        table = [[offset.get((x, y), z) for y, z in enumerate(row)] for x, row in enumerate(parent)]
        assert sum(a != b for row, original in zip(table, parent) for a, b in zip(row, original)) == 40
        assert P**2 - 40 > 3 * P
        swap = sorted(rng.sample(range(P), 2))
        groups.append([('parent', swap, parent), ('trade', swap, table)])

    cells = 0
    for ticket, models in zip(public['tickets'], groups):
        assert len(ticket) == len(models)
        for packet, (law, swap, table) in zip(ticket, models):
            answer = answers[packet['id']]
            assert answer['law'] == law and answer['swap'] == swap and answer['table'] == table
            assert all(sorted(line) == list(range(P)) for axis in (table, zip(*table)) for line in axis)
            raw = dict(zip(swap, reversed(swap)))
            assert packet['labels'] == [raw.get(table[x][y], table[x][y]) for x, y in FIT]
            assert answer['normalized_forecast'] == [table[x][y] for x, y in HELD]
            assert answer['physical_forecast'] == [raw.get(table[x][y], table[x][y]) for x, y in HELD]
            cells += P**2
    assert len(groups) == len(public['tickets'])
    return cells


def digest_table(table):
    return sha256(b''.join(bytes(row) for row in table)).hexdigest()


def grade(case, answer):
    survivors = case['survivors']
    menu = charts(P)
    generating = menu.index(tuple(answer['swap']))
    fits = []
    total_held_compatible = true_charts = 0
    all_forecasts = []
    for item in survivors:
        truth = item['table'] == answer['table']
        forecasts = dict(item['chart_forecasts'])
        matching = sum(word == answer['physical_forecast'] for word in forecasts.values())
        total_held_compatible += matching
        true_charts += generating in forecasts
        all_forecasts.extend(forecasts.values())
        fits.append({'table_sha256': digest_table(item['table']), 'coefficients': item['coefficients'],
                     'true': truth, 'chart_count': len(forecasts), 'held_compatible_chart_count': matching,
                     'generating_chart': generating in forecasts,
                     'correct_normalized_forecast': item['normalized_forecast'] == answer['normalized_forecast'],
                     'correct_generating_forecast': forecasts.get(generating) == answer['physical_forecast'],
                     'first_two_charts': [menu[i] for i in sorted(forecasts)[:2]]})
    assert true_charts <= 1
    agreements = []
    for hold in zip(*all_forecasts):
        domain = set(hold)
        agreements.append(hold[0] if len(domain) == 1 else None)
    passing = (len(fits) == 1 and fits[0]['true'] and fits[0]['generating_chart'] and
               fits[0]['correct_normalized_forecast'] and fits[0]['correct_generating_forecast'])
    return {'accepted_tables': len(fits), 'accepted_charts': len(all_forecasts),
            'ambient_charts': len(menu) - case['outcomes'].get('ambient_contradiction', 0),
            'generating_chart_count': true_charts, 'qualifies_true': passing,
            'holdout_matching_charts': total_held_compatible,
            'unanimous_forecast': agreements,
            'correct_unanimous': sum(a == b for a, b in zip(agreements, answer['physical_forecast'])),
            'outcomes': case['outcomes'], 'tables': fits}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fitted_hash')
    parser.add_argument('seal_hash')
    parser.add_argument('audit_hash')
    args = parser.parse_args()
    start = process_time()
    public = read_json(BULK / 'fitted.json', args.fitted_hash)
    seal = read_json(BULK / 'sealed.json', args.seal_hash)
    audit = read_json(RESULTS / 'audit.json', args.audit_hash)
    assert seal['fitted_hash'] == audit['fitted_hash'] == args.fitted_hash
    assert audit['seal_hash'] == args.seal_hash and seal['answer_hash'] == public['answer_hash']
    tiny = read_json(RESULTS / 'tiny.json')
    assert tiny['f5']['size'] == 161_280 and tiny['unseen']['normalized_tables'] == 1
    answers = read_json(BULK / 'answers.json', public['answer_hash'])
    seed_replay = verify_disclosures(public, answers)
    stats = {dose: {law: Counter() for law in ('legal', 'higher', 'cyclic')} for dose in DOSES}
    tickets = []
    records = {}
    for disclosed, reported in zip(public['tickets'], seal['tickets']):
        tickets.append({key: reported[key] for key in ('cpu_seconds', 'capped')})
        for packet in disclosed:
            ident = packet['id']
            answer = answers[ident]
            law = 'legal' if answer['law'] in LEGAL else answer['law']
            record = {'id': ident, 'group': answer['case'], 'law': law, 'fault': answer['swap'],
                      'fit_outputs': packet['labels'], 'held_outputs': answer['physical_forecast'],
                      'truth_sha256': digest_table(answer['table']), 'doses': {}}
            if law in ('parent', 'trade'):
                record['shift'] = answer['parameters']['shift']
            records[ident] = record
            for dose in DOSES:
                entry = reported['cases'].get(ident, {}).get(str(dose))
                if entry is None:
                    if law in stats[dose]:
                        stats[dose][law]['capped'] += 1
                    continue
                evaluation = grade(entry, answer)
                record['doses'][dose] = evaluation
                if law not in stats[dose]:
                    continue
                tally = stats[dose][law]
                tally.update({'complete': 1, 'accepted_packets': int(bool(evaluation['accepted_tables'])),
                              'holdout_compatible_packets': int(bool(evaluation['holdout_matching_charts'])),
                              'unique_true': int(evaluation['qualifies_true']),
                              'single_generating_chart': int(evaluation['accepted_charts'] ==
                                                             evaluation['generating_chart_count'] == 1),
                              'multiple_tables': int(evaluation['accepted_tables'] > 1),
                              'accepted_charts': evaluation['accepted_charts'],
                              'ambient_charts': evaluation['ambient_charts'],
                              'correct_unanimous': evaluation['correct_unanimous'],
                              'unanimous': sum(a is not None for a in evaluation['unanimous_forecast'])})
    passed = {dose: stats[dose]['legal']['unique_true'] >= 20 and all(
        stats[dose][law]['accepted_packets'] + stats[dose][law]['capped'] <= 2 for law in ('higher', 'cyclic'))
        for dose in DOSES}
    receipt = {'qualifies': passed[4], 'by_dose': stats, 'qualifies_by_dose': passed, 'tickets': tickets,
               'records': records, 'plant_cells_replayed': seed_replay,
               'reveal_cpu_seconds': round(process_time() - start, 6),
               'pins': [pin(BULK / name) for name in ('fitted.json', 'answers.json', 'sealed.json',
                                                     'protocol_frozen.md')]}
    digest = write_json(RESULTS / 'main.json', receipt)
    print(f'reveal {digest}  qualifies by dose {passed}  {seed_replay} planted cells replayed')
    for dose in DOSES:
        print(dose, {k: dict(v) for k, v in stats[dose].items()})


if __name__ == '__main__':
    main()
