"""One frozen first-eight exploratory trial with conditional shuffled controls."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
ACTUAL = ROOT / 'scratch/luna_first_eight_input_v1.json'
BRIEF = ROOT / 'scratch/luna_breadth_brief_v3.md'
WEIGHT_DIR = ROOT / 'results/recency_language_trial_v1'
MODEL_DIR = ROOT / 'results/context_search_trial_v1'
BASELINE = WEIGHT_DIR / 'baseline.exe'
SOFT = ROOT / 'results/soft_recency_search_attempt02/soft_recency_anneal.exe'
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
LANGUAGES = {'en': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'fi': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'}
CASES = [dataset + '_' + language for dataset in ['actual', 'shuffle_01', 'shuffle_02'] for language in LANGUAGES]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, obj):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(obj, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def get(path):
    return json.loads(path.read_bytes())


def verify_pins():
    started = get(OUT / 'STARTED.json')
    for path, expected in started['pins'].items():
        if sha((ROOT / path).read_bytes()) != expected:
            raise ValueError('Pinned source/input changed: ' + path)
    return started


def initialize():
    assert sys.flags.optimize == 0
    brief = BRIEF.read_text(encoding='utf-8-sig')
    matches = re.findall(r'^SHA256:\s*([a-f0-9]{64})$', brief, re.M)
    if len(matches) != 1:
        raise ValueError('Expected exactly one literal digest field in the isolated-input brief')
    dependencies = [Path(__file__), OUT / 'component_controls.py',
        ROOT / 'scripts/homophonic_anneal.cpp', BASELINE,
        ROOT / 'results/soft_recency_search_attempt02/soft_recency_anneal.cpp', SOFT,
        ROOT / 'scripts/context_rerank_v1.py', ROOT / 'scripts/recency_component_refiner_v1.py',
        WEIGHT_DIR / 'case_01.weights.txt', WEIGHT_DIR / 'case_02.weights.txt',
        MODEL_DIR / 'en.ngram.json.gz', MODEL_DIR / 'fi.ngram.json.gz']
    save(OUT / 'STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(),
        'expected_actual_sha256': matches[0], 'brief_normalized_utf8_sha256': sha(brief.encode('utf-8')),
        'pins': {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in dependencies},
        'hypothesis': 'Forward numeric trigrams map through one shared83label-to-letter key; each fixed homophone pool avoids its most recent output label, with memory reset at each body. EN26 orFI29 letters-only content; initialmarkers omitted.',
        'cases': CASES, 'body_names': NAMES, 'body_lengths': LENGTHS,
        'native_menu': {'seeds': {'en': 10071001, 'fi': 10071002}, 'restarts': 12, 'proposals_per_restart': 200000,
                        'temperature': [20, .05], 'swap_probability': .2,
                        'soft_penalty': '20*(proposal-1)/(P-1)', 'process_cap_seconds': 60},
        'context_stage': 'Unchanged WB maxcontext5, unigramalpha0.5, 5acceptedsteepest changes; use allbaseline12 and everyavailable soft unrestricted/legalsavedrestartmap. Bothunrestricted andlegal-only channels; cap120seconds.',
        'component_stage': 'SameWBscore and5changecap; infercomponents onlyfromconsecutiveABA. Frozencomponent-only andsingle-plus-component channels. Seeds:contextbestunrestricted,contextbestlegalifpresent,softbestlegalifpresent,baselinebest. Atmost4seeds, noanswerselection; cap120seconds.',
        'final_selection': 'Highest context score among observed legal context/component finalists and explicitbestlegal records, ties bymap thenrecordid. Report unconstrained winner separately and preserve all outputs. No fragment-based selection.',
        'shuffles': {'count': 2, 'seeds': [2026100701, 2026100702], 'attempts_per_body': 1000,
                     'rule': 'Independently shuffle each original body preserving its full label multiset; reject adjacent identical labels. Keep first accepted draw. A cap isUNKNOWN; never reseed. Same search seed/budget perlanguage across actual and shuffles.'},
        'calibration_status': 'Exactfour-case fullrecovery gate remainsFAILED. Previouscombinedpipeline recovered2/4controls exactly. Atomiccomponentmove has generated controls only. This is justified exploratorycandidate generation, not a passed reliability gate.',
        'decision': 'Only a concrete, coherent complete8body interpretation under onefixedkey is a lead for subsequent fullmessage/marker/allnine verification. Missingkey,low score,partialwords orcaps areINCONCLUSIVE and do not exclude a language/cipher family. Shuffles are two descriptive controls, not a calibrated pvalue.',
        'scope': 'The firsteight are repeatedly reused, not a blindholdout. No raw/ninth access. Publicbackgroundmayinclude allnine-derivedfacts; ninth is not claimed statistically untouched.',
    })
    controls = []
    for command in [[sys.executable, str(ROOT / 'scripts/context_rerank_v1.py'), '--self-test'],
                    [sys.executable, str(ROOT / 'scripts/recency_component_refiner_v1.py'), '--self-test'],
                    [sys.executable, str(OUT / 'component_controls.py')]]:
        proc = subprocess.run(command, capture_output=True, timeout=60, cwd=ROOT)
        controls.append({'command': command, 'returncode': proc.returncode, 'stdout': proc.stdout.decode(errors='replace'), 'stderr': proc.stderr.decode(errors='replace')})
        if proc.returncode:
            save(OUT / 'CONTROL_FAILURE.json', {'status': 'UNKNOWN_CONTROL_ERROR', 'controls': controls})
            raise ValueError('Control failed; actual input remains unopened')
    save(OUT / 'CONTROLS.json', {'status': 'PASS', 'controls': controls})
    print('FROZEN_AND_CONTROLS_PASS_NO_ACTUAL_READ')


def prepare():
    started = verify_pins()
    assert get(OUT / 'CONTROLS.json')['status'] == 'PASS'
    save(OUT / 'INPUT_EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat()})
    raw = ACTUAL.read_bytes()
    if sha(raw) != started['expected_actual_sha256']:
        raise ValueError('Actual isolated-input digest mismatch')
    rows = json.loads(raw)['body_rows']
    assert [name for name, _ in rows] == NAMES and [len(body) for _, body in rows] == LENGTHS
    assert all(type(v) is int and 0 <= v < 83 for _, body in rows for v in body)
    assert len({v for _, body in rows for v in body}) == 83
    assert all(a != b for _, body in rows for a, b in zip(body, body[1:]))
    datasets = {'actual': {'body_rows': rows}}
    diagnostics = []
    for ordinal, seed in enumerate(started['shuffles']['seeds'], 1):
        rng = random.Random(seed)
        shuffled, attempts = [], []
        for name, body in rows:
            for attempt in range(1, 1001):
                candidate = body.copy()
                rng.shuffle(candidate)
                if all(a != b for a, b in zip(candidate, candidate[1:])):
                    assert Counter(candidate) == Counter(body)
                    shuffled.append([name, candidate])
                    attempts.append(attempt)
                    break
            else:
                save(OUT / 'PREPARE_FAILURE.json', {'status': 'UNKNOWN_SHUFFLE_CAP', 'seed': seed, 'body': name})
                raise ValueError('Fixed shuffle cap exhausted')
        dataset = f'shuffle_{ordinal:02d}'
        datasets[dataset] = {'body_rows': shuffled}
        diagnostics.append({'dataset': dataset, 'seed': seed, 'attempts_by_body': attempts})
    save(OUT / 'DATASETS.json', {'format': 'fixed-first-eight-context-datasets-v1', 'datasets': datasets})
    save(OUT / 'PREPARE_RESULT.json', {'status': 'PASS', 'actual_sha256': sha(raw),
         'datasets_sha256': sha((OUT / 'DATASETS.json').read_bytes()), 'shuffles': diagnostics,
         'all_marginals_preserved': True, 'all_no_adjacent_equal_labels': True, 'ninth_access': False})
    print(json.dumps({'status': 'PREPARED', 'datasets': list(datasets), 'shuffle_attempts': diagnostics}))


def external_stage(case_dir, name, command, *, payload=None, cap=60, candidate_path=None):
    begin = time.monotonic()
    try:
        proc = subprocess.run(command, input=payload, capture_output=True, timeout=cap, cwd=ROOT)
        with (case_dir / (name + '.stdout')).open('xb') as stream:
            stream.write(proc.stdout)
        result = {'status': 'COMPLETE' if proc.returncode == 0 else 'UNKNOWN_EXECUTION_ERROR',
                  'returncode': proc.returncode, 'stderr': proc.stderr.decode(errors='replace')}
        if proc.returncode == 0:
            try:
                result['candidate'] = json.loads(proc.stdout if candidate_path is None else candidate_path.read_bytes())
            except (ValueError, OSError) as exc:
                result.update(status='UNKNOWN_OUTPUT_ERROR', error=str(exc))
    except subprocess.TimeoutExpired as exc:
        result = {'status': 'UNKNOWN_TIME_CAP'}
        with (case_dir / (name + '.partial.stdout')).open('xb') as stream:
            stream.write(exc.stdout or b'')
    result['elapsed_seconds'] = time.monotonic()-begin
    if payload is not None:
        result['stdin_sha256'] = sha(payload)
    save(case_dir / (name + '.json'), result)
    return result


def run_case(case_id):
    started = verify_pins()
    assert case_id in CASES
    case_dir = OUT / case_id
    case_dir.mkdir(exist_ok=False)
    save(case_dir / 'EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat(), 'case_id': case_id,
                                     'started_sha256': sha((OUT / 'STARTED.json').read_bytes())})
    prepared = get(OUT / 'PREPARE_RESULT.json')
    raw = (OUT / 'DATASETS.json').read_bytes()
    assert sha(raw) == prepared['datasets_sha256']
    dataset, language = case_id.rsplit('_', 1)
    rows = json.loads(raw)['datasets'][dataset]['body_rows']
    bodies = [body for _, body in rows]
    alphabet = LANGUAGES[language]
    weights = WEIGHT_DIR / ('case_01.weights.txt' if language == 'en' else 'case_02.weights.txt')
    seed = started['native_menu']['seeds'][language]
    payload = (f'HOMOPHONIC_ANNEAL_V1\n{len(alphabet)}\n{seed} 12 200000\n20 0.05 0.2\n'
               + weights.read_text(encoding='ascii') + '8 0\n'
               + ''.join(str(len(b)) + ' ' + ' '.join(map(str, b)) + '\n' for b in bodies)).encode('ascii')
    stages = {}
    for name, executable in [('baseline', BASELINE), ('soft', SOFT)]:
        stages[name] = external_stage(case_dir, name, [str(executable)], payload=payload)
        if stages[name]['status'] != 'COMPLETE':
            save(case_dir / 'RESULT.json', {'status': stages[name]['status'], 'failed_stage': name, 'case_id': case_id})
            print(case_id + ' UNKNOWN')
            return
    baseline, soft = stages['baseline']['candidate'], stages['soft']['candidate']
    assert baseline['proposals_completed'] == soft['proposals_completed'] == 2400000
    seeds = [{'id': 'baseline_' + str(r['restart']), 'map': r['map']} for r in baseline['restart_results']]
    for row in soft['restart_results']:
        for channel in ['unconstrained', 'legal']:
            if row[channel] is not None:
                seeds.append({'id': 'soft_' + channel + '_' + str(row['restart']), 'map': row[channel]['snapshot']['map']})
    inputs = {'format': 'context-rerank-input-v1', 'case_id': case_id, 'alphabet': alphabet,
              'ciphertext_bodies': bodies, 'seed_maps': seeds}
    save(case_dir / 'context_input.json', inputs)
    model_path = MODEL_DIR / (language + '.ngram.json.gz')
    context_path = case_dir / 'context_candidates.json'
    stages['context'] = external_stage(case_dir, 'context', [sys.executable, str(ROOT / 'scripts/context_rerank_v1.py'),
        '--model', str(model_path), '--input', str(case_dir / 'context_input.json'), '--output', str(context_path)], cap=120, candidate_path=context_path)
    if stages['context']['status'] != 'COMPLETE':
        save(case_dir / 'RESULT.json', {'status': stages['context']['status'], 'failed_stage': 'context', 'case_id': case_id})
        print(case_id + ' UNKNOWN')
        return
    context = stages['context']['candidate']
    component_seeds = [{'id': 'context_unrestricted', 'map': context['best_unconstrained']['map']}]
    if context['best_legal'] is not None:
        component_seeds.append({'id': 'context_legal', 'map': context['best_legal']['map']})
    if soft['legal_best'] is not None:
        component_seeds.append({'id': 'soft_legal', 'map': soft['legal_best']['snapshot']['map']})
    component_seeds.append({'id': 'baseline', 'map': baseline['map']})
    save(case_dir / 'component_input.json', {**inputs, 'seed_maps': component_seeds})
    component_path = case_dir / 'component_candidates.json'
    stages['component'] = external_stage(case_dir, 'component', [sys.executable, str(ROOT / 'scripts/recency_component_refiner_v1.py'),
        '--model', str(model_path), '--input', str(case_dir / 'component_input.json'), '--output', str(component_path)], cap=120, candidate_path=component_path)
    if stages['component']['status'] != 'COMPLETE':
        save(case_dir / 'RESULT.json', {'status': stages['component']['status'], 'failed_stage': 'component', 'case_id': case_id})
        print(case_id + ' UNKNOWN')
        return
    component = stages['component']['candidate']
    candidates = []
    for stage, output in [('context', context), ('component', component)]:
        for index, candidate in enumerate(output['top_candidates']):
            candidates.append({'id': stage + '_finalist_' + str(index), **candidate})
        for which in ['best_legal', 'best_unconstrained']:
            if output[which] is not None:
                candidates.append({'id': stage + '_' + which, **output[which]})
    key = lambda record: (-record['score'], tuple(record['map']), record['id'])
    legal = [c for c in candidates if c['legal']]
    best_legal = min(legal, key=key) if legal else None
    best_unconstrained = min(candidates, key=key)
    def decoded(candidate):
        return None if candidate is None else [[name, ''.join(alphabet[candidate['map'][label]] for label in body)] for name, body in rows]
    result = {'status': 'COMPLETE_EXPLORATORY', 'case_id': case_id, 'dataset': dataset, 'language': language,
              'alphabet': alphabet, 'candidate_count': len(candidates), 'candidates': candidates,
              'best_legal': best_legal, 'best_unconstrained': best_unconstrained,
              'best_legal_decoded_bodies': decoded(best_legal), 'best_unconstrained_decoded_bodies': decoded(best_unconstrained),
              'recency_components': component['recency_components'],
              'context_seed_count': len(seeds), 'component_seed_count': len(component_seeds),
              'gate_status': 'Fullnaturalrecovery gate remainsFAILED; this is exploratory, not a calibrated decoder or cipher/language exclusion.',
              'ninth_access': False}
    save(case_dir / 'RESULT.json', result)
    print(json.dumps({'case_id': case_id, 'status': result['status'], 'candidates': len(candidates),
                      'best_legal_score': None if best_legal is None else best_legal['score'],
                      'best_unconstrained_score': best_unconstrained['score']}))


if __name__ == '__main__':
    if sys.flags.optimize:
        raise RuntimeError('This experiment requires assertions enabled')
    mode = sys.argv[1]
    if mode == 'initialize':
        initialize()
    elif mode == 'prepare':
        prepare()
    else:
        run_case(mode)
