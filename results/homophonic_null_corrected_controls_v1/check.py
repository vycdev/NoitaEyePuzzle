"""Correct known-key fixtures and independent key-enumeration oracle for one null."""
from datetime import datetime, timezone
import hashlib
import importlib.util
from itertools import product
import json
from pathlib import Path
import random
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
HELPER = ROOT / 'results/homophonic_null_design_v1/run_controls.py'
SEED = 2026100523


def write(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def oracle_by_keys(bodies, source):
    """Enumerate character keys; never infer a key from positional source matches."""
    labels = sorted({v for body in bodies for v in body})
    chars = sorted(set(source))
    witnesses = set()
    for null in labels:
        used = [v for v in labels if v != null]
        for values in product(chars, repeat=len(used)):
            key = dict(zip(used, values))
            if len(set(values)) < 2:
                continue
            decoded = [''.join(key[v] for v in body if v != null) for body in bodies]
            if any(not word for word in decoded):
                continue
            options = [[i for i in range(len(source) - len(word) + 1)
                        if source.startswith(word, i)] for word in decoded]
            if any(not positions for positions in options):
                continue
            for starts in product(*options):
                witnesses.add((null, tuple(starts), tuple(sorted(key.items()))))
    return sorted(witnesses)


def encoded_fixture():
    source = 'ABACADABBCADABACAD'
    key = {'A': [0, 3], 'B': [2], 'C': [1], 'D': [4]}
    starts = (0, 6)
    bodies = []
    for start in starts:
        counts = {char: 0 for char in key}
        body = []
        for i, char in enumerate(source[start:start + 6]):
            variants = key[char]
            body.append(variants[counts[char] % len(variants)])
            counts[char] += 1
            if i in (0, 2, 5):
                body.append(7)
        bodies.append(body)
    used = {v for body in bodies for v in body if v != 7}
    decoder = {v: char for char, variants in key.items() for v in variants if v in used}
    return source, bodies, (7, starts, tuple(sorted(decoder.items())))


def main():
    source_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    helper_hash = hashlib.sha256(HELPER.read_bytes()).hexdigest()
    write('STARTED.json', {
        'started_utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': source_hash,
        'helper_sha256': helper_hash, 'seed': SEED, 'actual_input_access': False,
        'model': 'Exactly one observed global null label; other observed labels each emit one fixed character, homophones allowed; common map across bodies; nonempty projections and at least two emitted characters.',
        'menu': 'Known source ABACADABBCADABACAD, starts0/6 length6, A:[0,3] B:[2] C:[1] D:[4], null7 inserted after offsets0/2/5. Require full planted witness. Three provable negatives and 250 random two-body tiny cases with independent exhaustive character-key oracle.',
        'timeout_seconds': 60, 'helper_usage': 'Imports only fast_witnesses; original self_test is not executed.',
    })
    begun = time.monotonic()
    spec = importlib.util.spec_from_file_location('original_null_helpers', HELPER)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    source, bodies, planted = encoded_fixture()
    found = helper.fast_witnesses(bodies, source)
    expected = oracle_by_keys(bodies, source)
    if found != expected or planted not in found:
        raise ValueError('Full planted witness or independent key-oracle disagreement')
    negatives = [
        ('shared-key-conflict', [[0, 7, 1], [1, 7, 0]], 'AB'),
        ('two-nulls-required', [[0, 7, 1, 8]], 'AB'),
        ('one-character-degeneracy', [[0, 7, 0, 7], [0, 7, 0]], 'AAAAAAAA'),
    ]
    for name, cipher, reference in negatives:
        if helper.fast_witnesses(cipher, reference) or oracle_by_keys(cipher, reference):
            raise ValueError('Provable negative failed: ' + name)
    rng = random.Random(SEED)
    cases = []
    for index in range(250):
        reference = ''.join(rng.choice('ABC') for _ in range(7))
        cipher = [[rng.randrange(4) for _ in range(rng.randrange(3, 7))] for _ in range(2)]
        a = helper.fast_witnesses(cipher, reference)
        b = oracle_by_keys(cipher, reference)
        if a != b:
            raise ValueError('Key-oracle mismatch at case ' + str(index))
        cases.append({'case': index, 'source': reference, 'bodies': cipher, 'witnesses': len(a)})
    elapsed = time.monotonic() - begun
    if elapsed > 60:
        raise TimeoutError('Synthetic cap exceeded')
    result = {
        'status': 'PASS_SYNTHETIC_ONLY', 'source_sha256': source_hash, 'helper_sha256': helper_hash,
        'positive': {'source': source, 'bodies': bodies, 'planted_witness': planted,
                     'all_witnesses': found, 'candidate_null_labels': sorted({w[0] for w in found}),
                     'null_unique': sorted({w[0] for w in found}) == [7], 'full_planted_witness_recovered': True},
        'negative_names': [row[0] for row in negatives], 'random_exact_oracle_cases': cases,
        'elapsed_seconds': elapsed, 'actual_input_access': False,
        'limit': 'Tiny known-source matcher calibration only; no natural/full-size recovery and no Eye screen.',
    }
    write('result.json', result)
    write('COMPLETION.json', {'status': result['status'], 'result_sha256': hashlib.sha256((OUT / 'result.json').read_bytes()).hexdigest(),
          'source_sha256': source_hash, 'helper_sha256': helper_hash, 'random_cases': 250,
          'negative_cases': 3, 'positive_witnesses': len(found), 'candidate_null_labels': result['positive']['candidate_null_labels'],
          'actual_input_access': False, 'elapsed_seconds': elapsed})
    print(json.dumps({'status': result['status'], 'positive_witnesses': len(found),
                     'null_labels': result['positive']['candidate_null_labels'], 'elapsed_seconds': elapsed}))


if __name__ == '__main__':
    main()
