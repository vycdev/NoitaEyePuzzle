"""Frozen native unknown-text recovery calibration; public synthetic plants only."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import importlib.util
import json
import random
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HELPER = ROOT / 'scripts/aki_substitution_calibration_v3.py'
HELPER_SHA = '532ac85c06582cfdf6dc63fe549da4de7517170736c504abbf865ee98ce7ef62'
AKI = ROOT / 'scripts/aki_25cell_source_screen.py'
AKI_SHA = 'cb791c618fc17bc35a1134bfdfac26b8cbe84d2b2529dbebb33d8ddf614fe7c5'
CPP = ROOT / 'scripts/bijective25_anneal.cpp'
BINARY = ROOT / 'scratch/bijective25_native_v1/bijective25_anneal.exe'
RESTARTS, PROPOSALS = 16, 100000


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(name, value):
    with (HERE / name).open('x', encoding='utf-8', newline='\n') as out:
        json.dump(value, out, indent=2, ensure_ascii=False)
        out.write('\n')


def load(path, digest, name):
    assert sha(path.read_bytes()) == digest
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def menu():
    return {
        'utc': datetime.now(timezone.utc).isoformat(),
        'driver_sha256': sha(Path(__file__).read_bytes()), 'cpp_sha256': sha(CPP.read_bytes()),
        'binary_sha256': sha(BINARY.read_bytes()),
        'helper_sha256': HELPER_SHA, 'aki_sha256': AKI_SHA,
        'sources': {
            'English': {'path': 'data/reference_texts/kalevala_english_pg5186.txt',
                        'sha256': 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017',
                        'alphabet': 'ABCDEFGHIKLMNOPQRSTUVWXYZ'},
            'Finnish': {'path': 'data/reference_texts/kalevala_finnish_pg7000.txt',
                        'sha256': '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631',
                        'alphabet': 'ABCDEFGHIJKLMNOPQRSTUVÅÄÖ'},
        },
        'menu': 'Both public snapshots; normalize PG-inner NFC-uppercase-NFC fixed25alphabet; first80percent trains quadgram and unigram model, final914characters split115,115,114x6. First6 fit, final2 heldout. Hidden keys and phases identical to frozen prior Python calibration. Full125 eye-trigram encoder, literal replay. Native receives only fit tapes and source-prefix model. Each positive and count-shuffled negative has16restarts x100000swaps, total-score temperature20to0.2,60sec externalcap each.',
        'seeds': {'plant': [250610061, 250610062], 'shuffle': [250610071, 250610072],
                  'positive': [250610081, 250610082], 'negative': [250610082, 250610083]},
        'restarts': RESTARTS, 'proposals': PROPOSALS,
        'admission': 'Exact all-used-label key and both heldout bodies for each language. Unseen reset entries may remain ambiguous. Scores alone are not success.',
        'limits': 'Calibration after prior Python timeouts; frozen method adjusted on synthetic fixtures, not an untouched algorithm. Shared known phase/reset and full125 encoder are weaker controls than independent resets or the actual83-value domain.',
        'actual_input_access': False,
    }


def native_input(training, alphabet, model, bodies, seed):
    codes = {c: i for i, c in enumerate(alphabet)}
    weights = [model['floor']] * 390625
    for gram, value in model['logp'].items():
        index = 0
        for c in gram:
            index = index * 25 + codes[c]
        weights[index] = value
    counts = Counter(training)
    fields = [f'{seed} {RESTARTS} {PROPOSALS}', ' '.join(str(counts[c]) for c in alphabet),
              ' '.join(format(v, '.17g') for v in weights), str(len(bodies))]
    fields.extend(str(len(row)) + ' ' + ' '.join(map(str, row)) for row in bodies)
    return '\n'.join(fields) + '\n'


def execute(tag, training, alphabet, model, tapes, key, plaintext, seed, helper):
    wire = native_input(training, alphabet, model, tapes[:6], seed)
    started = time.monotonic()
    write(tag + '_STARTED.json', {'seed': seed, 'wire_sha256': sha(wire.encode()), 'fit_bodies': 6,
                                'heldout_sent_to_solver': False, 'cap_seconds': 60})
    try:
        result = subprocess.run([str(BINARY)], input=wire, text=True, capture_output=True, timeout=60, check=False)
        if result.returncode:
            record = {'status': 'UNKNOWN_PROCESS_ERROR', 'stderr': result.stderr, 'returncode': result.returncode}
        else:
            record = json.loads(result.stdout)
            found = tuple(alphabet[i] for i in record['key'])
            assert sorted(record['key']) == list(range(25))
            oracle_score = helper.score_bodies(tapes[:6], found, model)
            assert abs(oracle_score - record['score']) < 1e-6
            record['score_independently_recomputed'] = oracle_score
            record['metrics'] = helper.metrics(found, key, tapes, alphabet, plaintext[6:])
    except subprocess.TimeoutExpired:
        record = {'status': 'UNKNOWN_EXTERNAL_TIMEOUT'}
    record['elapsed_seconds'] = time.monotonic() - started
    write(tag + '_result.json', record)
    print(json.dumps({'case': tag, 'status': record['status'], 'elapsed': record['elapsed_seconds'],
                      'metrics': {k: v for k, v in record.get('metrics', {}).items() if k != 'decoded_bodies'}}), flush=True)
    return record


def main():
    if sys.argv[1:] == ['freeze']:
        write('STARTED.json', menu())
        print('FROZEN before public corpus reads')
        return
    protocol = json.loads((HERE / 'STARTED.json').read_text(encoding='utf-8'))
    assert sha(Path(__file__).read_bytes()) == protocol['driver_sha256']
    assert sha(CPP.read_bytes()) == protocol['cpp_sha256']
    assert sha(BINARY.read_bytes()) == protocol['binary_sha256']
    helper, aki = load(HELPER, HELPER_SHA, 'lang'), load(AKI, AKI_SHA, 'aki')
    assert helper.SOURCES == protocol['sources']
    summaries = {}
    for language in ('English', 'Finnish'):
        spec = protocol['sources'][language]
        raw = (ROOT / spec['path']).read_bytes()
        assert sha(raw) == spec['sha256']
        alphabet = spec['alphabet']
        filtered = helper.normalize_public(raw, alphabet, aki)
        plaintext, windows = helper.select_windows(filtered)
        training = filtered[:windows['training_end']]
        model = helper.load_quadgrams(training, alphabet)
        key = list(alphabet)
        random.Random(helper.PLANT_SEEDS[language]).shuffle(key)
        key = tuple(key)
        encoded = helper.encode_plaintexts(plaintext, alphabet, key, helper.PHASES, aki)
        assert encoded['status'] == 'ENCODED'
        tapes = encoded['bodies']
        replay = helper.independently_replay(plaintext, tapes, encoded['values'], key, helper.PHASES, aki)
        write(language + '_plant.json', {'source': spec, 'windows': windows, 'key': key, 'plaintext': plaintext,
                                       'tapes': tapes, 'values': encoded['values'], 'phases': helper.PHASES,
                                       'replay': replay, 'normalized_sha256': sha(filtered.encode()),
                                       'training_sha256': sha(training.encode()), 'model_quadgram_count': model['training_quadgrams']})
        positive = execute(language + '_positive', training, alphabet, model, tapes, key, plaintext,
                           helper.SOLVER_SEEDS[language], helper)
        shuffled = [list(row) for row in tapes]
        rng = random.Random(helper.SHUFFLE_SEEDS[language])
        for row in shuffled:
            rng.shuffle(row)
        negative = execute(language + '_shuffle', training, alphabet, model, shuffled, key, plaintext,
                           helper.SOLVER_SEEDS[language] + 1, helper)
        summaries[language] = {'positive': positive['status'], 'negative': negative['status'],
            'recovery': positive.get('metrics', {}).get('exact_all_observed_key', False),
            'heldout_exact': positive.get('metrics', {}).get('heldout_exact_bodies', 0)}
    write('COMPLETION.json', {'status': 'CALIBRATION_COMPLETE', 'languages': summaries,
                             'actual_input_access': False})


if __name__ == '__main__':
    main()
