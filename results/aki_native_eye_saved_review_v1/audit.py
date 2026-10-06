from __future__ import annotations
import hashlib, json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
TRIAL = ROOT / 'results/aki_native_eye_trial_v2'
PRIOR = ROOT / 'results/aki_25cell_eye_screen_v2/english_letters_only/result.json'
TRIAL_SOURCE = ROOT / 'scripts/aki_native_language_trial.py'
CASE_NAMES = [f'{lang}_phase{phase}' for lang in ('English', 'Finnish') for phase in (0, 1, 2)]
BODY_NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
BODY_LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]

def sha(raw): return hashlib.sha256(raw).hexdigest()

def audit():
    started = json.loads((HERE / 'STARTED.json').read_text(encoding='utf-8'))
    if sha(Path(__file__).read_bytes()) != started['auditor_sha256']:
        raise ValueError('audit source changed after STARTED')
    trial_started_bytes = (TRIAL / 'STARTED.json').read_bytes()
    trial_started = json.loads(trial_started_bytes.decode('utf-8-sig'))
    if sha(trial_started_bytes) != started['trial_started_sha256']:
        raise ValueError('trial STARTED changed after audit freeze')
    execution_bytes = (TRIAL / 'EXECUTION_STARTED.json').read_bytes()
    execution = json.loads(execution_bytes.decode('utf-8-sig'))
    if sha(execution_bytes) != started['execution_started_sha256']:
        raise ValueError('trial execution marker changed after audit freeze')
    if execution['started_sha256'] != sha(trial_started_bytes):
        raise ValueError('execution marker does not bind trial STARTED')
    if trial_started['input_sha256_from_brief'] != started['expected_input_sha256']:
        raise ValueError('trial input identity differs from frozen audit expectation')
    if trial_started['cases'] != started['cases'] or len(trial_started['cases']) != 6:
        raise ValueError('case inventory mismatch')
    if trial_started['solver']['seconds_per_case'] != 60:
        raise ValueError('per-case cap mismatch')
    for name, digest in trial_started['source_hashes'].items():
        if sha((ROOT / name).read_bytes()) != digest:
            raise ValueError('pinned source changed: ' + name)
    source_text = TRIAL_SOURCE.read_text(encoding='utf-8')
    source_checks = {
        'fit_only_native_input': 'wire = control.native_input(training, alphabet, model, tapes[:6], seed)' in source_text,
        'heldout_receipt_false': "'heldout_sent_to_solver': False" in source_text,
        'heldout_decoded_after_fit': "decoded = [''.join(key[label] for label in tape) for tape in tapes]" in source_text,
        'native_score_recomputed': 'score = helper.score_bodies(tapes[:6], key, model)' in source_text,
        'heldout_score_separate': 'helper.score_bodies(tapes[6:], key, model)' in source_text,
        'non_exclusion_completion': "'status': 'CANDIDATE_SEARCH_COMPLETE'" in source_text and "'key_or_plaintext_verified': False" in source_text,
    }
    if not all(source_checks.values()): raise ValueError('fit/heldout/outcome source contract mismatch')
    prior_bytes = PRIOR.read_bytes()
    prior = json.loads(prior_bytes.decode('utf-8-sig'))
    tape_checks = []; case_summaries=[]; output_hashes={}
    total_texts = 0
    for index, case in enumerate(trial_started['cases']):
        tag = f"{case['language']}_phase{case['phase']}"
        result_path = TRIAL / f'{tag}_result.json'
        phase_started_path = TRIAL / f'{tag}_STARTED.json'
        case_started = json.loads(phase_started_path.read_text(encoding='utf-8-sig'))
        result_bytes = result_path.read_bytes(); result = json.loads(result_bytes.decode('utf-8-sig'))
        output_hashes[result_path.relative_to(ROOT).as_posix()] = sha(result_bytes)
        if case_started['language'] != case['language'] or case_started['phase'] != case['phase'] or case_started['seed'] != case['seed']:
            raise ValueError('case marker differs from frozen case menu: ' + tag)
        if case_started.get('heldout_sent_to_solver') is not False:
            raise ValueError('heldout body was sent to native solver: ' + tag)
        if result['status'] != 'COMPLETE': raise ValueError('case did not complete: ' + tag)
        if (result['language'], result['phase'], result['seed']) != (case['language'], case['phase'], case['seed']):
            raise ValueError('result case identity mismatch: ' + tag)
        if result['input_sha256'] != started['expected_input_sha256']:
            raise ValueError('result input hash mismatch: ' + tag)
        if result['source'] != trial_started['sources'][case['language']]:
            raise ValueError('result source identity mismatch: ' + tag)
        key = result.get('key_characters')
        if not isinstance(key, list) or len(key) != 25 or len(set(key)) != 25:
            raise ValueError('candidate is not a 25-character bijection: ' + tag)
        if set(key) != set(trial_started['sources'][case['language']]['alphabet']):
            raise ValueError('candidate key alphabet differs from case alphabet: ' + tag)
        decoded = result['decoded_bodies']; tapes = result['register_tapes']
        if list(decoded.keys()) != BODY_NAMES or list(tapes.keys()) != BODY_NAMES:
            raise ValueError('all eight named bodies are not saved in canonical order: ' + tag)
        if sum(map(len, decoded.values())) != 914:
            raise ValueError('decoded bodies do not total 914 characters: ' + tag)
        body_eq=[]
        for body_index, name in enumerate(BODY_NAMES):
            tape=tapes[name]; text=decoded[name]
            if len(tape) != BODY_LENGTHS[body_index] or len(text) != BODY_LENGTHS[body_index]:
                raise ValueError('body length mismatch: ' + tag + ':' + name)
            if any(type(label) is not int or not 0 <= label < 25 for label in tape):
                raise ValueError('register tape label outside 0..24: ' + tag + ':' + name)
            direct=''.join(key[label] for label in tape)
            if direct != text: raise ValueError('key-to-tape text mismatch: ' + tag + ':' + name)
            prior_body=prior['bodies'][body_index]
            prior_phase=next((p for p in prior_body['phases'] if p['phase']==case['phase']),None)
            if prior_body['body'] != name or prior_phase is None or prior_phase['register_label_tape'] != tape:
                raise ValueError('tape differs from named prior phase result: ' + tag + ':' + name)
            body_eq.append(True)
        if not math.isfinite(result['fit_score_per_quad']) or not math.isfinite(result['heldout_score_per_quad']):
            raise ValueError('nonfinite fit or held-out score: ' + tag)
        fit_quads=sum(length-3 for length in BODY_LENGTHS[:6])
        heldout_quads=sum(length-3 for length in BODY_LENGTHS[6:])
        if abs(result['fit_score_per_quad'] - result['fit_score_recomputed']/fit_quads)>1e-9:
            raise ValueError('fit score denominator mismatch: ' + tag)
        if result.get('direct_literal_decode') != 'PASS':
            raise ValueError('direct literal decode not marked pass: ' + tag)
        phase_tapes=True
        tape_checks.append({'case':tag,'all_eight_key_decodes_match_saved_text':all(body_eq),
                            'all_eight_tapes_match_prior_named_result':True,'events':sum(map(len,tapes.values()))})
        case_summaries.append({'case':tag,'status':result['status'],'elapsed_seconds':result['elapsed_seconds'],
            'fit_score_per_quad':result['fit_score_per_quad'],'heldout_score_per_quad':result['heldout_score_per_quad'],
            'fit_quad_count':fit_quads,'heldout_quad_count':heldout_quads,'key_is_25_bijection':True,
            'events':sum(map(len,tapes.values())),'source_sha256':result['source']['sha256']})
        total_texts+=len(decoded)
    completion_bytes=(TRIAL/'COMPLETION.json').read_bytes(); completion=json.loads(completion_bytes.decode('utf-8-sig'))
    if completion['status']!='CANDIDATE_SEARCH_COMPLETE' or completion['key_or_plaintext_verified'] is not False:
        raise ValueError('completion overstates candidate search result')
    if len(completion['cases'])!=6 or any(x['status']!='COMPLETE' for x in completion['cases']):
        raise ValueError('completion case summary mismatch')
    return {'status':'PASS_SAVED_ARTIFACT_AUDIT','trial_started_sha256':sha(trial_started_bytes),
      'execution_marker_sha256':sha(execution_bytes),'completion_sha256':sha(completion_bytes),
      'case_result_sha256':output_hashes,'source_hashes':trial_started['source_hashes'],
      'source_contract_checks':source_checks,'cases':case_summaries,'tape_checks':tape_checks,
      'case_count':len(case_summaries),'tape_count':sum(len(x['tape_checks']) if 'tape_checks' in x else 8 for x in case_summaries),
      'decoded_body_count':total_texts,'events_per_case':914,
      'limitations':'Saved-output audit only: no input/corpus reread. It checks key-to-saved-tape text consistency and exact tape equality to the named prior per-phase result, not a fresh ciphertext re-encryption or independent language-model rebuild. Search remains a candidate result; it does not establish a unique or verified plaintext, marker/ninth-message explanation, or language conclusion.'}

if __name__ == '__main__':
    result=audit(); raw=(json.dumps(result,indent=2,ensure_ascii=False)+'\n').encode('utf-8')
    (HERE/'review.json').write_bytes(raw)
    (HERE/'COMPLETION.json').write_text(json.dumps({'status':result['status'],
        'auditor_sha256':json.loads((HERE/'STARTED.json').read_text(encoding='utf-8'))['auditor_sha256'],
        'review_sha256':sha(raw)},indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'cases':result['case_count'],'decoded_bodies':result['decoded_body_count']}))
