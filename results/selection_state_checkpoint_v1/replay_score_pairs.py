"""Post-answer Python replay of the four frozen synthetic selected/true pairs."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
TRIAL = ROOT / 'results/recency_legal_seed_design_v1/attempt_06'
CASES = ['EN_725', 'EN_925', 'FI_725', 'FI_925']

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path):
    return json.loads(path.read_bytes())

def save(name, record):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(record, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write('\n')

def freeze():
    prepare = read(TRIAL / 'PREPARE_RESULT.json')
    previous = read(ROOT / 'results/legal_seed_coordinate_checkpoint_v1/RESULT.json')
    seal = read(TRIAL / 'SELECTION_FREEZE.json')
    deps = ['results/recency_legal_seed_design_v1/attempt_06/contextual_model.py',
            'scripts/context_rerank_v1.py',
            'results/context_search_trial_v1/en.ngram.json.gz',
            'results/context_search_trial_v1/fi.ngram.json.gz',
            'results/lexical_selection_diagnostic_v1/en_token_probabilities.json',
            'results/lexical_selection_diagnostic_v1/fi_token_probabilities.json']
    save('SCORE_PAIR_STARTED.json', {
        'status': 'FROZEN_POST_ANSWER_DIAGNOSTIC',
        'utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': sha(Path(__file__).read_bytes()),
        'dependencies': {p: sha((ROOT / p).read_bytes()) for p in deps},
        'expected_input_sha256': prepare['fixture_sha256'],
        'expected_selection_sha256': seal['selection_sha256'],
        'expected_evaluation_sha256': previous['pins']['results/recency_legal_seed_design_v1/attempt_06/EVALUATION_RESULT.json'],
        'case_order': CASES,
        'menu': 'Only selected versus true map for each of four already evaluated synthetic cases. Independently recompute Python raw contextual body masses and uniform chronological channel. No search, fitting or selection changes.',
        'scope': 'Answers already known. Diagnostic only; no fresh recovery, holdout or actual Eye result.',
        'truth_input': 'Previously frozen EVALUATION_RESULT body strings. The true key is reconstructed by aligning generated ciphertext with those strings; separate truth fixture is not needed.'
    })

def channel(bodies, mapping):
    sizes = Counter(mapping)
    logp = 0.0
    for body in bodies:
        used = {}
        for q in body:
            c = mapping[q]
            if used.get(c) == q:
                raise ValueError('Illegal map')
            choices = sizes[c] - (c in used)
            if choices <= 0:
                raise ValueError('No legal homophone')
            logp -= math.log(choices)
            used[c] = q
    return logp

def run():
    started = read(OUT / 'SCORE_PAIR_STARTED.json')
    assert sha(Path(__file__).read_bytes()) == started['source_sha256']
    for p, h in started['dependencies'].items():
        assert sha((ROOT / p).read_bytes()) == h, p
    save('SCORE_PAIR_EXECUTION.json', {
        'status': 'POST_ANSWER_REPLAY_REGISTERED_BEFORE_INPUT_ACCESS',
        'utc': datetime.now(timezone.utc).isoformat(),
        'started_sha256': sha((OUT / 'SCORE_PAIR_STARTED.json').read_bytes()),
        'target_files_opened_in_this_execution': False,
        'no_search': True
    })
    docs = {}
    for name, key in [('SOLVER_INPUT.json', 'expected_input_sha256'),
                      ('SELECTION.json', 'expected_selection_sha256'),
                      ('EVALUATION_RESULT.json', 'expected_evaluation_sha256')]:
        raw = (TRIAL / name).read_bytes()
        assert sha(raw) == started[key], name
        docs[name] = read(TRIAL / name)
    spec = importlib.util.spec_from_file_location('pair_context_model', TRIAL / 'contextual_model.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    inputs = {x['case_id']: x for x in docs['SOLVER_INPUT.json']['cases']}
    selections = {x['case_id']: x for x in docs['SELECTION.json']['cases']}
    evaluations = {x['case_id']: x for x in docs['EVALUATION_RESULT.json']['cases']}
    models = {}
    rows = []
    for cid in CASES:
        case, selected, e = inputs[cid], selections[cid]['selected'], evaluations[cid]
        bodies, alphabet = case['ciphertext_bodies'], case['alphabet']
        assert len(bodies) == 8 and sum(map(len, bodies)) == 914
        assert [len(b) for b in bodies] == list(map(len, e['truth_bodies']))
        true_map = [None] * 83
        for body, plain in zip(bodies, e['truth_bodies']):
            for q, c in zip(body, plain):
                value = alphabet.index(c)
                assert true_map[q] in (None, value)
                true_map[q] = value
        assert None not in true_map
        lang = case['language'].lower()
        if lang not in models:
            models[lang] = mod.load_context_model(lang)[0]
        alternatives = []
        for label, mp in [('selected', selected['map']), ('truth', true_map)]:
            texts = [''.join(alphabet[mp[q]] for q in b) for b in bodies]
            expected = e['decoded_bodies'] if label == 'selected' else e['truth_bodies']
            assert texts == expected
            text_scores = [models[lang].score(s) for s in texts]
            raw_text, ch = sum(text_scores), channel(bodies, mp)
            alternatives.append({'label': label, 'body_raw_text_scores': text_scores,
                                 'raw_text_score': raw_text, 'channel_log_probability': ch,
                                 'joint_score': raw_text + ch, 'physical_legality': True})
        a, b = alternatives
        assert abs(a['raw_text_score'] - selected['text_score']) < 1e-7
        assert abs(a['joint_score'] - selected['joint_score']) < 1e-7
        counts = Counter(q for body in bodies for q in body)
        changed = [q for q in range(83) if selected['map'][q] != true_map[q]]
        rows.append({'case_id': cid, 'alternatives': alternatives,
                     'changed_labels': [{'label': q, 'occurrences': counts[q],
                                         'selected': alphabet[selected['map'][q]],
                                         'truth': alphabet[true_map[q]]} for q in changed],
                     'truth_minus_selected_text': b['raw_text_score'] - a['raw_text_score'],
                     'truth_minus_selected_channel': b['channel_log_probability'] - a['channel_log_probability'],
                     'truth_minus_selected_joint': b['joint_score'] - a['joint_score']})
        print(json.dumps({k: v for k, v in rows[-1].items() if k != 'alternatives'}), flush=True)
    save('SCORE_PAIR_REPLAY_RESULT.json', {
        'status': 'PASS_POST_ANSWER_SCORE_REPLAY', 'cases': rows,
        'scope': 'Selected and true maps only, all answers known. No optimization or newly selected map; independent Python replay of raw contextual score and chronological channel. No actual Eye data.',
        'producer_selected_scores_match': True,
        'source_sha256': started['source_sha256']
    })

if __name__ == '__main__':
    {'freeze': freeze, 'run': run}[sys.argv[1]]()
