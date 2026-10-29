"""One sequential worker. Stage barriers prevent Eye access on either failed gate."""
import os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
           'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[_v] = '1'
import argparse
import collections
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import sys
import time
sys.dont_write_bytecode = True
from shape import counts, b_value, statistic, distribution, quantile, OPEN, LENGTHS, NAMES

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
GEN = OUT/'generated'
LANE2 = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
START = dt.datetime.fromisoformat('2026-10-29T14:01:00+00:00')
BOOT = time.monotonic()
INITIAL = (dt.datetime.now(dt.timezone.utc)-START).total_seconds()


def save(name, value):
    (OUT/name).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def load(name):
    return json.loads((OUT/name).read_text())


def pin(path):
    p = Path(path)
    data = p.read_bytes()
    return {'path': str(p), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    charge = max((now-START).total_seconds(), INITIAL+time.monotonic()-BOOT)
    row = {'stage': stage, 'utc': now.isoformat(), 'charged_awake_seconds': charge,
           'remaining_seconds': 10800-charge,
           'basis': 'maximum UTC elapsed and monotonic plus setup; owner says Mac never sleeps'}
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n')
    print(json.dumps(row), flush=True)
    assert charge < 10800, 'owner three-hour cap'


def cohort_specs():
    specs = []
    for m in [8, 12, 16]:
        specs.append({'cohort': f'armA-m{m}', 'task': 'finite_m_redteam_20261029',
                      'file': f'main_m{m}.jsonl', 'filter': {'law': f'm{m}'}, 'role': 'control'})
    specs += [
        {'cohort': 'TC-uniform-m16', 'task': 'two_class_deck_20261029',
         'file': 'pilot_packets.jsonl', 'filter': {'id': 'UNIFORM-m16'}, 'role': 'control'},
        {'cohort': 'Hb-base-m20', 'task': 'static_label_bias_20261029',
         'file': 'pilot_packets.jsonl', 'filter': {'id': 'BASE-m20'}, 'role': 'control'},
        {'cohort': 'TC-m16-L2', 'task': 'two_class_deck_20261029',
         'file': 'confirm_packets.jsonl', 'filter': {'id': 'TC-m16-L2'}, 'role': 'reference'},
        {'cohort': 'TC-m16-L3', 'task': 'two_class_deck_20261029',
         'file': 'confirm_packets.jsonl', 'filter': {'id': 'TC-m16-L3'}, 'role': 'power'},
        {'cohort': 'Hb-m20-L3', 'task': 'static_label_bias_20261029',
         'file': 'confirm_packets.jsonl', 'filter': {'id': 'Hb-m20-L3'}, 'role': 'reference'},
        {'cohort': 'UR', 'task': 'marathon10_20261029',
         'file': 'confirm_packets.jsonl', 'filter': {'id': 'UR'}, 'role': 'power'}]
    for s in specs:
        s['path'] = str(LANE2/'results'/s['task']/'generated'/s['file'])
    return specs


def freeze():
    clock('stage0_before')
    assert not (OUT/'protocol.json').exists(), 'immutable freeze already exists'
    specs = cohort_specs()
    pins = {}
    for s in specs:
        p = Path(s['path'])
        manifest_path = p.parent.parent/'GENERATED_MANIFEST.json'
        manifest = json.loads(manifest_path.read_text())['files']
        expected = next(x for x in manifest if Path(x['path']).name == p.name)
        actual = pin(p)
        assert (actual['sha256'], actual['bytes']) == (expected['sha256'], expected['bytes'])
        pins[str(p)] = actual
        pins[str(manifest_path)] = pin(manifest_path)
    protocol = {
        'step': 125, 'lane': 5, 'start_utc': START.isoformat(), 'cap_awake_seconds': 10800,
        'freeze_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
        'question': 'Does the label-count shape distinguish static preference from no-preference decks, conditional on b?',
        'prior_exposure': 'Published all-nine b=110.9, C6/S2 corner, step114 failed opening-only top41 heldout test; no new Eye counts or count-shape scores inspected before this freeze. All-nine results are descriptive, not a reserved-message test.',
        'framing': {'names': NAMES, 'lengths': LENGTHS, 'c0': 'exclude exactly once; use c1 bodies'},
        'mask': {'name': 'b', 'opening_excluded_t_less_than': OPEN, 'repeat_endpoint_exclusions': [[] for _ in OPEN],
                 'retained': 876, 'rule': 'The card b mask is opening-only. Keep first fork and every repeat endpoint; bc is not used. Same fixed positions for every packet.'},
        'statistic': {'name': 'variance-standardized two-level Gaussian profile likelihood gain',
                      'counts': 'All83 labels including zeros, pooled over fixed876 retained positions',
                      'formula': 'z=(count-mean)/population_sd; T=2 max(0,max_r sum_a log[q exp(-(z_a+p*d)^2/(2v))+p exp(-(z_a-q*d)^2/(2v))] -(83/2)log(v) + sum_a z_a^2/2)',
                      'constants': {'high_weight_p': '41/83', 'low_weight_q': '42/83', 'grid_r': 'j/200, j=0..199', 'd': 'r/sqrt(p*q)', 'v': '1-r^2'},
                      'meaning': 'Higher favors two levels after removing mean and variance. Gaussian mixture is a profile-shape score, not a probability model for correlated deck counts. No chi-square reference or asymptotic p-value. No model, direction, grid or threshold tuning on Eye.',
                      'constant_profile_value': 0},
        'b_match': {'center': 110.9, 'half_width': 10, 'inclusive_interval': [100.9,120.9],
                    'formula': '(83*sum counts^2-N^2)/N'},
        'cohorts': specs,
        'split': 'Within each control cohort in saved manifest order, zero-based even ordinal=threshold training, odd ordinal=calibration validation. Paired armA sources share ordinal/split. Positive confirmation trial namespaces disjoint from every control namespace. No positive packet used to choose threshold.',
        'threshold': 'T > inverse-ECDF 95th percentile of b-matched training controls (strict greater). Numeric threshold sealed in THRESHOLD.json before validation statistics are computed; inverseECDF index ceil(.95*n)-1.',
        'calibration_gate': 'At least64 b-matched validation controls AND at least64 b-matched threshold-training controls, then validation flags/n <= .05. Report both denominators, all cohort strata and exact binomial intervals; no population guarantee.',
        'fallback': {'condition': 'Either control split has fewer64 b-matched plants', 'namespace': 125000000,
                     'rule': 'Generate uniform m8/m12 using pinned step98 source/key law, sequential trial IDs125000000+i, law m8 for i%4<2 else m12, even i train odd i validation, keep all draws and stop as soon as both selected splits have64. Maximum4096 plants or charge9000s; insufficiency=STOP, no Eye.',
                     'implementation': 'Task-local copy of step98 generator functions, pinned before any fresh generation; no source or key tuning.'},
        'power_gate': 'Only after calibration PASS: on disjoint saved confirmation packets within same b window, T>sealed threshold in >=60% of TC-m16-L3 AND >=60% of UR, each n>0. Hb and L2 descriptive. Any failed gate stops; no alternative statistic, threshold or Eye access.',
        'eye': {'path': 'data/derived/messages.json', 'access': 'Only after both gates PASS, one raw read and one primary T computation. Independent implementation reuses cached exact bodies. No plaintext inference.',
                'rank': 'Against each full cohort and each b-matched cohort: inclusive <=, >= counts, add-one tails; intervals inverse ECDF.',
                'reading': {'TWO-LEVEL': 'T>threshold and inside inclusive central95 of b-matched TC-L3 OR UR',
                            'ONE-LEVEL': 'Inside inclusive central90 of b-matched validation controls and T below BOTH TC-L3 and UR b-matched tenth percentiles',
                            'AMBIGUOUS': 'otherwise'},
                'high_labels': 'Publish exactly41 labels with highest b-mask pooled counts, ties lower numeric label; publish numeric-sorted set and ranked counts. This descriptive set is frozen by rule, not used by statistic or any fit. No set on failed gate.'},
        'audit': 'Second separately written scalar implementation recomputes32 control values (round-robin first available per cohort), plus cached Eye value only if authorized. Exact counts and absolute error<1e-9 required.',
        'input_pins': list(pins.values()),
        'code_pins': [pin(OUT/x) for x in ['shape.py','run.py','recount.py']],
        'owned_paths': ['results/label_preference_shape_20261029/', 'notes/LABEL_PREFERENCE_SHAPE_20261029.md', 'notes/pending/step125_IDEAS_ROWS.md'],
        'safety': 'Single sequential worker; numerical threads1; no subagents. No scratch/private fixture/historical answers/game/saves/logins/contact/external posts/settings/process intervention. Cross-clone reads only exact synthetic paths; all writes local. No recovery-gate credit or shared-ledger edits.'}
    save('protocol.json', protocol)
    (OUT/'protocol.sha256').write_text(pin(OUT/'protocol.json')['sha256']+'  protocol.json\n')
    clock('stage0_after_frozen')


def verify_freeze():
    assert pin(OUT/'protocol.json')['sha256'] == (OUT/'protocol.sha256').read_text().split()[0]
    p = load('protocol.json')
    for item in p['code_pins']:
        assert pin(item['path']) == item, item['path']
    return p


def packets(spec):
    ordinal = 0
    for line in Path(spec['path']).open():
        z = json.loads(line)
        if not all(z.get(k) == v for k,v in spec['filter'].items()):
            continue
        # Ciphertext and metadata only enter the statistic. Synthetic plaintext/key unused.
        yield ordinal, {'S': z['S'], 'trial': z['trial'], 'key_hash': z['key_hash'],
                        'source_hash': z['source_hash'], 'language': z['language'],
                        'book': z['book'], 'saved_b': (z.get('scores') or z.get('values'))['b']}
        ordinal += 1


def materialize(spec, ordinal, z, with_statistic=True):
    c = counts(z['S'])
    b = b_value(c)
    assert abs(b-z['saved_b']) < 1e-9
    return {'cohort': spec['cohort'], 'ordinal': ordinal,
            **{k:v for k,v in z.items() if k not in ('S','saved_b')},
            'counts': c, 'b': b, 'b_matched': 100.9 <= b <= 120.9,
            'split': 'training' if ordinal%2==0 else 'validation',
            **({'statistic': statistic(c)} if with_statistic else {})}


def binomial(k, n):
    from scipy.stats import beta
    return {'flags': k, 'n': n, 'fraction': k/n if n else None,
            'exact95': [float(beta.ppf(.025,k,n-k+1)) if k else 0,
                        float(beta.ppf(.975,k+1,n-k)) if k<n else 1] if n else None}


def calibrate():
    clock('stage1_before')
    p = verify_freeze()
    assert not (OUT/'CALIBRATION.json').exists()
    controls = [s for s in p['cohorts'] if s['role']=='control']
    # Recount b only first; do not inspect validation T until numeric threshold sealed.
    rows = []
    audit = {s['cohort']: [] for s in controls}
    for spec in controls:
        for ordinal,z in packets(spec):
            row = materialize(spec, ordinal, z, False)
            rows.append(row)
            if len(audit[spec['cohort']]) < 7:
                audit[spec['cohort']].append((row, z['S']))
    selected = [r for r in rows if r['b_matched']]
    numbers = collections.Counter(r['split'] for r in selected)
    save('CONTROL_SELECTION.json', {'total': len(rows), 'b_matched': len(selected),
         'matched_splits': dict(numbers), 'cohorts': {s['cohort']: {'all': sum(r['cohort']==s['cohort'] for r in rows),
         'matched_training': sum(r['cohort']==s['cohort'] and r['split']=='training' for r in selected),
         'matched_validation': sum(r['cohort']==s['cohort'] and r['split']=='validation' for r in selected)} for s in controls}})
    if min(numbers.get('training',0), numbers.get('validation',0)) < 64:
        # This branch is handled by the task-local fresh generator before calibration resumes.
        save('NEEDS_FRESH.json', {'matched_splits': dict(numbers), 'status': 'fresh fallback required; no Eye'})
        clock('stage1_checkpoint_needs_fresh')
        return
    train = [r for r in selected if r['split']=='training']
    for row in train:
        row['statistic'] = statistic(row['counts'])
    cutoff = quantile([r['statistic'] for r in train], .95)
    save('THRESHOLD.json', {'freeze_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
         'training_n': len(train), 'threshold': cutoff, 'flag_rule': 'statistic strictly greater than threshold',
         'training_flags': sum(r['statistic']>cutoff for r in train),
         'training_ids': [[r['cohort'],r['trial']] for r in train]})
    for row in rows:
        if 'statistic' not in row:
            row['statistic'] = statistic(row['counts'])
    val = [r for r in rows if r['b_matched'] and r['split']=='validation']
    k = sum(r['statistic']>cutoff for r in val)
    result = {'pass': k/len(val) <= .05, 'threshold': cutoff,
              'all_controls': len(rows), 'b_matched_controls': len(selected),
              'training': binomial(sum(r['statistic']>cutoff for r in train),len(train)),
              'validation': binomial(k,len(val)),
              'cohorts': {s['cohort']: binomial(sum(r['statistic']>cutoff for r in val if r['cohort']==s['cohort']),sum(r['cohort']==s['cohort'] for r in val)) for s in controls},
              'Eye_access': False}
    (GEN/'controls.json').write_text(json.dumps(rows, separators=(',',':'))+'\n')
    audit_rows = []
    for index in range(7):
        for spec in controls:
            if index < len(audit[spec['cohort']]) and len(audit_rows)<32:
                row, bodies = audit[spec['cohort']][index]
                audit_rows.append({**row, 'statistic': statistic(row['counts']), 'S': bodies})
    assert len(audit_rows) == 32
    with (GEN/'audit_inputs.jsonl').open('x') as f:
        for row in audit_rows:
            f.write(json.dumps(row, separators=(',',':'))+'\n')
    save('CALIBRATION.json', result)
    print(json.dumps(result), flush=True)
    clock('stage1_after_PASS' if result['pass'] else 'stage1_after_FAIL_STOP')


def power():
    clock('stage2_before')
    p = verify_freeze()
    assert load('CALIBRATION.json')['pass'], 'calibration failed; no power or Eye'
    assert not (OUT/'POWER.json').exists()
    cutoff = load('THRESHOLD.json')['threshold']
    rows = []
    for spec in p['cohorts']:
        if spec['role']=='control':
            continue
        clock('stage2_before_'+spec['cohort'])
        for ordinal,z in packets(spec):
            rows.append(materialize(spec,ordinal,z))
    cohorts = {}
    for spec in p['cohorts']:
        if spec['role']=='control':
            continue
        all_rows = [r for r in rows if r['cohort']==spec['cohort']]
        chosen = [r for r in all_rows if r['b_matched']]
        k, n = sum(r['statistic']>cutoff for r in chosen),len(chosen)
        cohorts[spec['cohort']] = {'all_n': len(all_rows), 'matched': binomial(k,n),
            'matched_distribution': distribution([r['statistic'] for r in chosen]),
            'binding': spec['role']=='power', 'pass': bool(n and k/n>=.6) if spec['role']=='power' else None}
    ok = all(cohorts[name]['pass'] for name in ['TC-m16-L3','UR'])
    result = {'pass': ok, 'threshold': cutoff, 'cohorts': cohorts, 'Eye_access': False,
              'reading': 'GATES_PASS' if ok else 'STOP_POWER_FAIL; Eye not measured'}
    (GEN/'preference.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
    save('POWER.json', result)
    print(json.dumps(result), flush=True)
    clock('stage2_after_PASS' if ok else 'stage2_after_FAIL_STOP')


def eye():
    clock('stage3_before')
    p = verify_freeze()
    assert load('CALIBRATION.json')['pass'] and load('POWER.json')['pass']
    assert not (OUT/'EYE.json').exists()
    raw = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    bodies = [raw[name]['values'][1:] for name in NAMES]
    del raw
    c = counts(bodies)
    t = statistic(c)
    controls = json.loads((GEN/'controls.json').read_text())
    pref = json.loads((GEN/'preference.json').read_text())
    all_rows = controls+pref
    cutoff = load('THRESHOLD.json')['threshold']
    ranks = {}
    for spec in p['cohorts']:
        a = [r for r in all_rows if r['cohort']==spec['cohort']]
        ranks[spec['cohort']] = {'all': distribution([r['statistic'] for r in a],t),
            'b_matched': distribution([r['statistic'] for r in a if r['b_matched']],t)}
    val = [r['statistic'] for r in controls if r['split']=='validation' and r['b_matched']]
    ctrl = distribution(val,t)
    positives = [ranks[x]['b_matched'] for x in ['TC-m16-L3','UR']]
    two = t>cutoff and any(d['central95'][0]<=t<=d['central95'][1] for d in positives)
    one = ctrl['central90'][0]<=t<=ctrl['central90'][1] and all(t<d['tenth_percentile'] for d in positives)
    reading = 'TWO-LEVEL' if two else 'ONE-LEVEL' if one else 'AMBIGUOUS'
    high = sorted(range(83),key=lambda a:(-c[a],a))[:41]
    save('EYE.json', {'statistic': t, 'reading': reading, 'threshold': cutoff,
         'retained': 876, 'ranks': ranks, 'matched_validation_control': ctrl,
         'high_labels_numeric_order': sorted(high),
         'high_labels_count_order': [[a,c[a]] for a in high],
         'interpretation': 'Descriptive all-nine count-shape measurement; no cipher or plaintext identification.'})
    with (GEN/'audit_inputs.jsonl').open('a') as f:
        f.write(json.dumps({'cohort':'Eye','trial':None,'S':bodies,'counts':c,'statistic':t})+'\n')
    clock('stage3_after_one_primary_Eye_computation')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['freeze','calibrate','power','eye','checkpoint'])
    stage = parser.parse_args().stage
    if stage == 'checkpoint':
        clock('manual_checkpoint')
    else:
        globals()[stage]()
