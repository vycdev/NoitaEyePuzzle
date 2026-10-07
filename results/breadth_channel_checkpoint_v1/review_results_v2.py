"""Compare frozen independent artifacts; never open actual Eye input."""
import hashlib
import importlib.util
import itertools
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
NATIVE = ROOT / 'results/offset_rotor_source_native_v2'
PEER = ROOT / 'results/offset_rotor_source_actual_v3'
CAL = ROOT / 'results/offset_rotor_source_independent_cal_v2'
ORACLE = ROOT / 'results/offset_rotor_source_gate_v1/source_gate_v4.py'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def get(p):
    encoding = 'cp1252' if p == PEER/'STARTED.json' else 'utf-8-sig'
    return json.loads(p.read_text(encoding=encoding))

def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')

def verify(p, expected):
    assert sha(p) == expected.lower(), str(p)

def main():
    assert not sys.flags.optimize
    pins = [Path(__file__), ORACLE, NATIVE/'ACTUAL_STARTED.json', NATIVE/'ACTUAL_RESULT.json',
            NATIVE/'CALIBRATION_RESULT.json', PEER/'STARTED.json', PEER/'EXECUTION.json',
            PEER/'RESULT.json', PEER/'actual_screen_v3.py', PEER/'independent_screen_actual_v3.cpp',
            PEER/'independent_screen_actual_v3.exe', CAL/'STARTED.json', CAL/'EN_SURVIVORS.json',
            CAL/'FI_SURVIVORS.json', OUT/'CONTROL_REVIEW_RESULT.json',
            ROOT/'results/recency_channel_diagnostic_v1/RESULT.json',
            ROOT/'results/recency_channel_diagnostic_audit_v1/RESULT.json',
            ROOT/'results/recency_channel_likelihood_review_v1/RESULT.json']
    save('REVIEW_STARTED_V2.json', {'utc':datetime.now(timezone.utc).isoformat(),
        'pins':{p.relative_to(ROOT).as_posix():sha(p) for p in pins},
        'menu':'Saved-artifact comparison of all four rotor source screens and two source calibrations; source/binary pins; modular reversal proof controls on all819 three-label pairs through length3 overF5; compare 40 post-answer channel rows and prior root generated controls. No actual input read, no new source scans.',
        'orientation_deviation':'Peer reverses the entire source, while producer reverses the body. Compare equivalent reverse-case offsets by s -> N-98-s after proving the bijective variable transformation; do not claim oriented cipher hashes match.'})
    save('REVIEW_EXECUTION_V2.json', {'utc':datetime.now(timezone.utc).isoformat()})
    native_started = get(NATIVE/'ACTUAL_STARTED.json')
    for rel, digest in native_started['pins'].items():
        verify(ROOT/rel, digest)
    peer_started = get(PEER/'STARTED.json')
    for field, name in [('wrapper_sha256','actual_screen_v3.py'),
                        ('source_sha256','independent_screen_actual_v3.cpp'),
                        ('binary_sha256','independent_screen_actual_v3.exe')]:
        verify(PEER/name, peer_started[field])
    assert peer_started['input_expected_sha256'] == native_started['expected_actual_sha256'] == 'f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
    assert peer_started['cap_seconds_per_case'] == 60
    cal_started = get(CAL/'STARTED.json')
    for field, name in [('wrapper_sha256','calibrate_independent_v2.py'),
                        ('source_sha256','independent_screen_cal_v2.cpp'),
                        ('binary_sha256','independent_screen_cal_v2.exe')]:
        verify(CAL/name, cal_started[field])
    calibrations = []
    for c in get(NATIVE/'CALIBRATION_RESULT.json')['cases']:
        independent = get(CAL/(c['language'].upper()+'_SURVIVORS.json'))
        assert independent['status'] == 'COMPLETE'
        assert independent['offsets'] == c['survivor_offsets'] == [c['known_planted_offset']]
        assert independent['normalized']['normalized_length']-97 == c['eligible_offsets']
        calibrations.append({'language':c['language'], 'survivor_offsets':c['survivor_offsets'],
                             'eligible_offsets':c['eligible_offsets']})

    spec = importlib.util.spec_from_file_location('modular_oracle', ORACLE)
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    reversal_checks = 0
    for width in range(1,4):
        for cipher in itertools.product(range(3), repeat=width):
            for plain in itertools.product(range(3), repeat=width):
                assert oracle.compatible(cipher[::-1], plain, 5) == oracle.compatible(cipher, plain[::-1], 5)
                reversal_checks += 1
    assert reversal_checks == 819

    native = get(NATIVE/'ACTUAL_RESULT.json')
    peer = get(PEER/'RESULT.json')
    expected_menu = {(lang, direction) for lang in ['en','fi'] for direction in ['forward','reverse']}
    primary = {(r['language'],r['direction']):r for r in native['cases']}
    secondary = {(r['language'].lower(),r['direction']):r for r in peer['cases']}
    assert len(native['cases']) == len(peer['cases']) == 4
    assert set(primary) == set(secondary) == expected_menu
    compared = []
    for key, a in primary.items():
        b = secondary[key]
        assert b['status'] == 'COMPLETE'
        assert a['eligible_offsets'] == b['eligible_windows'] == a['normalized_length']-97
        assert a['normalized_length'] == b['normalized']['normalized_length']
        assert a['normalized_utf8_sha256'] == b['normalized']['normalized_utf8_sha256']
        assert b['normalized']['raw_sha256'] == native_started['sources'][key[0]]['sha256']
        assert b['input']['input_sha256'] == native_started['expected_actual_sha256']
        assert b['input']['east1_compact_json_sha256'] == primary[(key[0],'forward')]['cipher_json_sha256']
        assert b['window_count'] == len(b['offsets'])
        offsets = b['offsets'] if key[1] == 'forward' else sorted(a['normalized_length']-98-s for s in b['offsets'])
        assert a['survivor_offsets'] == offsets
        assert a['survivor_count'] == len(offsets) == 0
        assert a['cycle_rejections']+a['collision_rejections']+a['survivor_count'] == a['eligible_offsets']
        raw = get(PEER/(b['case']+'_raw_stdout.bin'))
        assert raw['offsets'] == b['offsets'] and raw['window_count'] == b['window_count']
        compared.append({'language':key[0], 'direction':key[1], 'eligible_offsets':a['eligible_offsets'],
            'survivor_offsets':offsets, 'normalized_utf8_sha256':a['normalized_utf8_sha256'],
            'root_cipher_json_sha256':a['cipher_json_sha256'],
            'peer_unreversed_cipher_json_sha256':b['input']['east1_compact_json_sha256'],
            'comparison':'same orientation' if key[1]=='forward' else 'equivalent after reversing event index and converting source offset'})
    assert sum(r['eligible_offsets'] for r in compared) == native['total_offsets'] == 2191614

    channel = get(ROOT/'results/recency_channel_diagnostic_v1/RESULT.json')
    audit = get(ROOT/'results/recency_channel_diagnostic_audit_v1/RESULT.json')
    verify(ROOT/'results/recency_channel_diagnostic_v1/RESULT.json', audit['source_and_input_pins']['diagnostic_result_sha256'])
    for rel, digest in audit['source_and_input_pins']['frozen_source_pins'].items():
        verify(ROOT/rel, digest)
    assert audit['status'] == 'PASS_POST_ANSWER_AUDIT'
    assert channel['natural_text_recovery_gate'] == audit['natural_text_recovery_gate'] == 'FAILED_UNCHANGED'
    assert audit['independent_recomputation']['all_40_rows_match']
    assert max(audit['source_and_input_pins']['max_score_comparison_error_nats'].values()) < 1e-8
    assert get(OUT/'CONTROL_REVIEW_RESULT.json')['status'] == 'PASS'

    save('REVIEW_RESULT.json', {'status':'PASS_SCOPED_RESULTS', 'previous_goal_turn':'PROGRESS',
        'goal_status':'ACTIVE_UNSOLVED', 'source_and_binary_pins_match':True,
        'source_calibrations':calibrations, 'actual_cases':compared, 'total_offsets':2191614,
        'rotor_source_disposition':'SCOPED_EXCLUSION_TWO_FIXED_EDITIONS_TWO_DIRECTIONS_EAST1_ONLY',
        'reversal_review':{'protocol_deviation':'Peer reversed the complete normalized source instead of the body. The literal oriented cipher inputs differ in reverse cases; we compare equivalent tests, not identical payloads.',
            'proof':'For width L, reversing i gives X(c[L-1-i])-Q(p[i])=L-1-i. Set Xprime=(L-1)-X and Qprime=-Q modulo83 to recover the producer equation. Both transforms are bijective; cycle consistency and same-kind forced collisions are invariant. A reversed-source offset s corresponds to forward-source offset N-L-s.',
            'exhaustive_small_controls':reversal_checks, 'full_converted_survivor_sets_agree':True},
        'channel_diagnostic':{'post_answer_records':40, 'recovery_gate':'FAILED_UNCHANGED',
            'margins_nats':audit['requested_wrong_minus_true_margins_nats'],
            'interpretation':'Wrong English key still outranks truth with either encoder likelihood. Known-answer Finnish comparison improves; no new recovery claim.'},
        'historical_length_and_forced_runs':'See CONTROL_REVIEW_RESULT.json: length-only scoped parity exclusion, independent forced-run controls, corrected injective rotor plant.',
        'preserved_limitations':['Python source-gate oracle/indentation/budget attempts and compiler temporary-directory failure preceded accepted controls.',
            'The first root saved-artifact review failed to decode the Windows-1252 peer STARTED marker. Its source and failure are preserved; v2 reads that exact marker with its original encoding.',
            'Independent actual v1 and v2 fail schema checks; v3 is a fresh pinned run, with a disclosed equivalent orientation change.',
            'The original rotor positive lacked Q injectivity; corrected generated controls supersede it for the stronger model.',
            'Original historical and forced-run producer controls lack separate pre-execution source pins; root pinned current sources before independent checks.',
            'Calibration peer EXECUTION.json is a final result record; do not treat it as the immutable pre-read execution marker used in the actual v3 screen.',
            'The likelihood math report overstates that comparing maps requires a prior: likelihood comparison alone does not, whereas a key posterior does.'],
        'ui_review':'Independent reviewer found explicit cumulative rules, scoped exclusions, recovery gates and revisit conditions. Reparented pair gate already declares arbitrary per-body offsets. All seven broad routes stay open.',
        'eye_solution':False, 'new_actual_input_read_by_this_review':False,
        'scope':'Repeatedly reused first-eight input, only east1 scanned. No private fixture, raw/ninth corpus or other candidate menu accessed. Broader rotor, historical, language and non-text routes remain open.'})
    print(json.dumps({'status':'PASS_SCOPED_RESULTS','cases':4,'offsets':2191614,'reversal_controls':819,'eye_solution':False}))

if __name__ == '__main__':
    main()
