"""Bounded common-reset unknown-text trial; six preregistered first-eight cases."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'scratch/luna_first_eight_input_v1.json'
BRIEF = ROOT / 'scratch/luna_breadth_brief_v3.md'
OUT = ROOT / 'results/aki_native_eye_trial_v2'
CONTROL = ROOT / 'results/aki_native_language_controls_v1/run.py'
CPP = ROOT / 'scripts/bijective25_anneal.cpp'
BINARY = ROOT / 'scratch/bijective25_native_v1/bijective25_anneal.exe'
AKI = ROOT / 'scripts/aki_25cell_source_screen.py'
HELPER = ROOT / 'scripts/aki_substitution_calibration_v3.py'
AKI_SHA = 'cb791c618fc17bc35a1134bfdfac26b8cbe84d2b2529dbebb33d8ddf614fe7c5'
HELPER_SHA = '532ac85c06582cfdf6dc63fe549da4de7517170736c504abbf865ee98ce7ef62'
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')


def load(path, digest, name):
    assert sha(path.read_bytes()) == digest
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def freeze():
    # Literal pre-existing brief hash is the input identity authority.
    brief = BRIEF.read_text(encoding='utf-8-sig')
    expected = 'f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
    hashes = re.findall(r'\b[a-fA-F0-9]{64}\b', brief)
    if expected not in hashes:
        raise ValueError('literal input SHA is missing from brief')
    control_protocol = json.loads((CONTROL.parent / 'STARTED.json').read_text(encoding='utf-8'))
    assert sha(CONTROL.read_bytes()) == control_protocol['driver_sha256']
    assert sha(CPP.read_bytes()) == control_protocol['cpp_sha256']
    assert sha(BINARY.read_bytes()) == control_protocol['binary_sha256']
    OUT.mkdir(exist_ok=False)
    write('STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(),
        'input_path': str(INPUT.relative_to(ROOT)), 'input_sha256_from_brief': expected,
        'source_hashes': {str(Path(__file__).relative_to(ROOT)): sha(Path(__file__).read_bytes()),
                          str(CONTROL.relative_to(ROOT)): sha(CONTROL.read_bytes()),
                          str(CPP.relative_to(ROOT)): sha(CPP.read_bytes()),
                          str(BINARY.relative_to(ROOT)): sha(BINARY.read_bytes()),
                          str(AKI.relative_to(ROOT)): AKI_SHA, str(HELPER.relative_to(ROOT)): HELPER_SHA},
        'sources': control_protocol['sources'],
        'cases': [{'language': lang, 'phase': phase, 'seed': 2026100620 + 3 * i + phase}
                  for i, lang in enumerate(('English', 'Finnish')) for phase in range(3)],
        'model': 'Pinned five25cellpermutations, canonicalforwardtrigrams, one arbitrary distinct25character reset shared by all8bodies after marker omission, one common phase0/1/2. Each case fixes its25letteralphabet andprefixtrainedlanguage model. Fit first6 bodies only; decode final2 using same key without refinement.',
        'scope': 'Actual isolatedfirsteight914events; extensively reused, not blind. Initialmarkers/ninth unavailable tothisrun. Commonresetafteromittedmarkers andcommonphase are hypotheses; arbitraryindependentresets/otheralphabets/models are untested.',
        'normalization': 'Same pinned publictextPGinner NFC-uppercase-NFC exact25alphabet; first80percent trains model, with no target Eye text used for training.',
        'solver': {'restarts': 16, 'proposals': 100000, 'temperature_start': 20, 'temperature_end': 0.2,
                   'seconds_per_case': 60, 'initialization': 'one frequency-order restart, then15 random bijections'},
        'interpretation': 'Heuristic candidate generation only. A low score or unreadable output cannot exclude this model. No automatic plaintext acceptance; inspect all complete outputs and require independent decode/re-encoding for a candidate.',
    })
    print('FROZEN six cases; no actual input or public source read')


def main():
    if sys.argv[1:] == ['freeze']:
        freeze()
        return
    protocol = json.loads((OUT / 'STARTED.json').read_text(encoding='utf-8'))
    for name, digest in protocol['source_hashes'].items():
        assert sha((ROOT / name).read_bytes()) == digest, name
    if (OUT / 'EXECUTION_STARTED.json').exists():
        raise RuntimeError('This frozen trial has already been attempted')
    review_bytes = (ROOT / 'results/aki_native_language_review_v1/result.json').read_bytes()
    review = json.loads(review_bytes.decode('utf-8-sig'))
    receipt = json.loads((ROOT / 'results/aki_native_language_review_v1/COMPLETION.json').read_text(encoding='utf-8-sig'))
    assert receipt['status'] == 'COMPLETED' and receipt['result_sha256'] == sha(review_bytes)
    assert review['status'] == 'PASS', 'independent positive-control review missing'
    write('EXECUTION_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
                                    'started_sha256': sha((OUT / 'STARTED.json').read_bytes()),
                                    'positive_review_sha256': sha((ROOT / 'results/aki_native_language_review_v1/COMPLETION.json').read_bytes())})
    helper = load(HELPER, HELPER_SHA, 'helper')
    aki = load(AKI, AKI_SHA, 'aki')
    control = load(CONTROL, protocol['source_hashes'][str(CONTROL.relative_to(ROOT))], 'control')
    assert helper.SOURCES == protocol['sources']
    assert control.RESTARTS == 16 and control.PROPOSALS == 100000
    raw = INPUT.read_bytes()
    assert sha(raw) == protocol['input_sha256_from_brief']
    rows = json.loads(raw.decode('utf-8-sig'))['body_rows']
    assert [name for name, _ in rows] == NAMES
    assert [len(values) for _, values in rows] == LENGTHS
    assert all(type(x) is int and 0 <= x < 83 for _, values in rows for x in values)
    models = {}
    for language, spec in protocol['sources'].items():
        text_bytes = (ROOT / spec['path']).read_bytes()
        assert sha(text_bytes) == spec['sha256']
        filtered = helper.normalize_public(text_bytes, spec['alphabet'], aki)
        training = filtered[:len(filtered) * 4 // 5]
        models[language] = (training, helper.load_quadgrams(training, spec['alphabet']))
    summaries = []
    for case in protocol['cases']:
        language, phase, seed = case['language'], case['phase'], case['seed']
        tag = language + '_phase' + str(phase)
        alphabet = protocol['sources'][language]['alphabet']
        training, model = models[language]
        tapes = [aki.label_tape(values, phase)[0] for _, values in rows]
        wire = control.native_input(training, alphabet, model, tapes[:6], seed)
        write(tag + '_STARTED.json', {'language': language, 'phase': phase, 'seed': seed,
                                     'wire_sha256': sha(wire.encode()), 'heldout_sent_to_solver': False})
        begin = time.monotonic()
        try:
            proc = subprocess.run([str(BINARY)], input=wire, text=True, capture_output=True, timeout=60, check=False)
            if proc.returncode:
                result = {'status': 'UNKNOWN_PROCESS_ERROR', 'stderr': proc.stderr, 'returncode': proc.returncode}
            else:
                result = json.loads(proc.stdout)
                assert sorted(result['key']) == list(range(25))
                key = tuple(alphabet[i] for i in result['key'])
                score = helper.score_bodies(tapes[:6], key, model)
                assert abs(score - result['score']) < 1e-6
                decoded = [''.join(key[label] for label in tape) for tape in tapes]
                for (_, values), text in zip(rows, decoded):
                    direct, _ = aki.simulate(key, values, phase)
                    assert ''.join(direct) == text
                result.update(key_characters=key, decoded_bodies=dict(zip(NAMES, decoded)),
                              register_tapes=dict(zip(NAMES, tapes)), fit_score_recomputed=score,
                              fit_score_per_quad=score / sum(len(t) - 3 for t in tapes[:6]),
                              heldout_score_per_quad=helper.score_bodies(tapes[6:], key, model) / sum(len(t) - 3 for t in tapes[6:]),
                              direct_literal_decode='PASS')
        except subprocess.TimeoutExpired:
            result = {'status': 'UNKNOWN_EXTERNAL_TIMEOUT'}
        result.update(language=language, phase=phase, seed=seed, elapsed_seconds=time.monotonic() - begin,
                      input_sha256=protocol['input_sha256_from_brief'], source=protocol['sources'][language],
                      training_sha256=sha(training.encode()), scope=protocol['scope'])
        write(tag + '_result.json', result)
        summary = {k: result.get(k) for k in ('language', 'phase', 'status', 'elapsed_seconds', 'fit_score_per_quad', 'heldout_score_per_quad')}
        summaries.append(summary)
        print(json.dumps(summary), flush=True)
    write('COMPLETION.json', {'status': 'CANDIDATE_SEARCH_COMPLETE', 'cases': summaries,
                             'key_or_plaintext_verified': False, 'ninth_or_marker_explanation': False})


if __name__ == '__main__':
    main()
