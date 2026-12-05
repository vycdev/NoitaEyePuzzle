"""Locate held-out defects in the trained reprise charts without refitting them."""

from collections import Counter
from itertools import product
import json
import time

import ending_tolerance
import endings
import replay
import reprises
import screen


def diagnostics(tape, setting, leg, lines, stem_widths, run, variant):
    start = setting.starts[leg]
    training = sum(map(len, lines[:2]))
    all_tokens = sum(lines, ())
    stop = start + len(all_tokens)
    observed = tape[start:stop]
    assert len(observed) == len(all_tokens)
    case_slots = ending_tolerance.endings_at(variant, setting.unit, lines[2:], training)
    known = run['chart']
    used = []
    for i, t in enumerate(all_tokens[training:], training):
        if t in known:
            used.append({'offset': start + i, 'line': 3 if i < training + len(lines[2]) else 4,
                         'token': t, 'case_bearing': i in case_slots, 'prediction': known[t],
                         'actual': observed[i], 'digits': format_base5(observed[i])})
    old_forecasts = [(i, t, g) for _, i, t, g, _, _ in run['forecasts']]
    assert old_forecasts == [(r['offset'], r['token'], r['prediction']) for r in used]
    retained = [i for i in range(len(all_tokens)) if i not in case_slots]
    text = tuple(all_tokens[i] for i in retained)
    raw = tuple(observed[i] for i in retained)
    equality = replay.representatives(text) == replay.representatives(raw)
    independent_cells = [(t, r) for t, r in zip(text, raw)]
    assert equality == (len(set(t for t, _ in independent_cells)) == len(set(independent_cells))
                        == len(set(r for _, r in independent_cells)))
    anchored = {r['token'] for r in used if not r['case_bearing']}
    support = len(anchored)
    pass_after_omission = equality and support >= (4 if setting.unit == 'letters' else 2)
    return {'forecasts': used, 'stem_or_other_named_types': sorted(anchored),
            'retained_equality': equality, 'pass_without_case_slots': pass_after_omission,
            'case_positions': sorted(start + k for k in case_slots),
            'retained_source': text, 'heldout_observed': observed[training:]}


def format_base5(value):
    return str(value // 25) + str(value // 5 % 5) + str(value % 5)


def alternative_check(tape, setting, leg, original_lines, chart, other_chart, variant):
    if tuple(map(len, variant)) != tuple(map(len, original_lines[2:])):
        return {'status': 'width'}
    a = setting.starts[leg]
    lines = original_lines[:2] + variant
    cut = len(lines[0]) + len(lines[1])
    tokens = sum(lines, ())
    b = a + len(tokens)
    seq = tape[a:b]
    known_predictions = [(a + i, chart[t], seq[i]) for i, t in enumerate(tokens) if i >= cut and t in chart]
    known_types = len(set(tokens[:cut]) & set(tokens[cut:]))
    forecasts = all(expected == actual for _, expected, actual in known_predictions)
    agree = replay.representatives(tokens) == replay.representatives(seq)
    exact = agree and known_types >= (4 if setting.unit == 'letters' else 2)
    agrees = {}
    inv = {}
    for g, token in zip(seq, tokens):
        if (token in agrees and agrees[token] != g) or (g in inv and inv[g] != token):
            assert not agree
            break
        agrees[token] = g
        inv[g] = token
    else:
        assert agree
        assert all(agrees[token] == expected for token, expected in chart.items())
    if exact:
        assert forecasts and tuple(agrees[t] for t in tokens) == seq
        assert all(seq[i] == agrees[t] for i, t in enumerate(tokens) if t in other_chart and t in chart)
    return {'status': 'pass' if exact else 'forecast' if not forecasts else 'pattern' if not agree else 'support',
            'named_types': known_types, 'first_forecast_conflict': next((x for x in known_predictions if x[1] != x[2]), None),
            'first_pattern_conflict': replay.first_conflict(tokens, seq, a)}


def run():
    started = time.perf_counter()
    stamp = screen.utc()
    primary = json.loads((screen.RESULTS / 'reprises.json').read_bytes())
    eyes, n_physical = replay.rebuild_eyes()
    assert eyes == screen.load_eyes()
    atlas = replay.atlas_rows(eyes)
    profiles, _, policies = reprises.read_reprises()
    arms, _ = reprises.origins_menu(profiles, policies)
    staged = reprises.stages_for(eyes, atlas, profiles, arms)
    assert screen.sha(screen.json_bytes([runs for _, _, _, runs in staged])) == primary['train_sha256']
    cases = endings.attested_endings()
    options = {unit: {f'{a}/{b}': endings.make_tail((a, b), unit)
                      for a, b in product(*(sorted(set(k)) for k in zip(*cases)))} for unit in policies}
    rows = []
    counts = Counter()
    for arm, source, settings, runs in staged:
        unit = arm[0]
        for s, local in zip(settings, runs):
            if local is None or any('chart' not in leg for leg in local):
                continue
            grade = screen.grade_setting(s, local, eyes, source)
            assert grade['status'] != 'pass'
            witnesses = []
            for i, place, learned in zip((0, 1), s.panels, local):
                source_index = i ^ s.assignment
                origin = arm[1 + source_index]
                variant = profiles[origin]['case']
                tape = eyes[place]
                lines, widths = source[unit][source_index]
                diag = diagnostics(tape, s, i, lines, widths, learned, variant)
                candidate_variants = {name: alternative_check(tape, s, i, lines, learned['chart'],
                                                              local[i ^ 1]['chart'], alternative)
                                      for name, alternative in options[unit].items()}
                accepted = [name for name, outcome in candidate_variants.items() if outcome['status'] == 'pass']
                diag['place'] = place
                diag['origin'] = origin
                diag['alternatives'] = candidate_variants
                diag['accepted'] = accepted
                diag['printed'] = profiles[origin]['printed']
                witnesses.append(diag)
                for forecast in diag['forecasts']:
                    prefix = 'case' if forecast['case_bearing'] else 'other'
                    counts[f'{prefix}_forecasts'] += 1
                    counts[f'{prefix}_errors'] += int(forecast['prediction'] != forecast['actual'])
                counts['masked_pass_legs'] += int(diag['pass_without_case_slots'])
                counts['exact_alternative_legs'] += bool(accepted)
            counts['masked_pass_pairs'] += all(w['pass_without_case_slots'] for w in witnesses)
            counts['exact_alternative_pairs'] += all(w['accepted'] for w in witnesses)
            rows.append({'arm': arm, 'setting': s.key, 'witnesses': witnesses})
    assert len(rows) == sum(v['counts'].get('both_train', 0) for v in primary['main'])
    output = {'started_utc': stamp, 'end_utc': screen.utc(), 'seconds': round(time.perf_counter() - started, 6),
              'physical_triangles': n_physical, 'replayed_training_seal': primary['train_sha256'],
              'trained_pairs': rows, 'counts': dict(counts)}
    screen.write(screen.RESULTS / 'reprise_forecasts.json', output)
    print(json.dumps({'trained_pairs': len(rows), 'counts': dict(counts), 'seconds': output['seconds']}))


if __name__ == '__main__':
    run()
