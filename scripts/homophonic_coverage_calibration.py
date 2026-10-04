"""High-coverage known-answer tests of the unchanged optional-COPY search.

Public reference passages only. No Eye input or private fixture is opened.
All seeds and results are retained; known answers never select optimizer states.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import homophonic_language_search as base
import homophonic_copy_language_search as search
import homophonic_coverage_plant as plants

ROOT = Path(__file__).resolve().parents[1]
BASE_SHA = 'b1b0709a5581b4e75328901dda32ce861294ddc46714132fbf313ff0ad7ac1d4'
COPY_SHA = '512252f649ad8206f8640f9c6cd16a9890afcd2188d29f7db623439c612206ae'
KERNEL_SHA = '1637210d9e0d71af56a60a224c72eddd58d5ab477b399335f75d5dcad074fc42'
PLANT_SHA = 'cb610d5ceeeb14798abaaf01d4fe3a3004a2274333f55a68a517d4111c2c2f75'
SETTINGS = {**search.SETTINGS, 'restarts': 12, 'proposals': 200000,
    'replicates': 3, 'base_plant_seed': 831006,
    'plant_seed_formula': '831006 + 10000*replicate + 100*language_ordinal + 10*mode_index',
    'shuffle_seed_offset': 1000000, 'search_seed_offset': 2000000}


def count_summary(bodies, opcode):
    counts = Counter(c for row in bodies for c in row)
    ordinary = [counts[c] for c in range(83) if c != opcode]
    return {'all_label_counts': [counts[c] for c in range(83)],
        'distinct_labels': len(counts), 'ordinary_min_count': min(ordinary),
        'ordinary_max_count': max(ordinary),
        'ordinary_mean_count': sum(ordinary) / len(ordinary),
        'copy_count': counts[opcode] if opcode is not None else 0,
        'no_adjacent_repeated_cipher_labels': all(a != b for row in bodies for a, b in zip(row, row[1:]))}


def diagnose(found, truth, recovery, mode):
    passed = (recovery['holdout_valid'] and recovery['holdout_character_accuracy'] >= .95 and
        recovery['fit_observed_ordinary_key_accuracy'] >= .95 and
        (mode != 'copy' or recovery['opcode_recovered']))
    gap = truth['score'] - found['train_score']
    tol = 1e-8 + 1e-9 * max(abs(truth['score']), abs(found['train_score']))
    if passed:
        status = 'RECOVERY_THRESHOLD_MET'
    elif gap > tol:
        status = 'SEARCH_DID_NOT_REACH_KNOWN_VALID_KEY_SCORE'
    elif gap < -tol:
        status = 'HIGHER_FIT_SCORE_DID_NOT_RECOVER_KNOWN_TEXT'
    else:
        status = 'RECOVERY_FAILED_AT_TIED_KNOWN_KEY_SCORE'
    return {'status': status, 'recovery_threshold_met': passed,
        'true_minus_found_fit_score': gap, 'score_comparison_tolerance': tol,
        'scope': 'known planted key is a feasible reference, not a proven global optimum'}


def validate_plant(plant, plain, alphabet, mode):
    bodies, key, opcode = plant['ciphertext'], plant['true_key'], plant['true_opcode']
    if len(bodies) != 8 or list(map(len, bodies)) != list(map(len, plain)):
        raise ValueError('unchanged eight known-answer passages required')
    if (mode == 'copy') != (opcode is not None):
        raise ValueError('plant mode and opcode disagree')
    if search.decode(bodies, key, opcode, alphabet) != plain:
        raise ValueError('independent sequential decoder did not recover planted text')
    fitting = count_summary(bodies[:6], opcode)
    heldout = count_summary(bodies[6:], opcode)
    if fitting['distinct_labels'] != 83 or fitting['ordinary_min_count'] < 1:
        raise ValueError('this fixed study requires all83 labels fitting-observed')
    if not fitting['no_adjacent_repeated_cipher_labels'] or not heldout['no_adjacent_repeated_cipher_labels']:
        raise ValueError('plant introduced adjacent identical ciphertext labels')
    return fitting, heldout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kernel', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    kernel = args.kernel.resolve()
    if args.output.exists():
        parser.error('fresh output required; existing trials must remain available')
    authorities = {}
    for name, path, sha in (
        ('base_module', Path(base.__file__), BASE_SHA),
        ('copy_module', Path(search.__file__), COPY_SHA),
        ('plant_module', Path(plants.__file__), PLANT_SHA),
        ('kernel_source', ROOT / 'scripts/homophonic_copy_anneal.cpp', KERNEL_SHA)):
        blob = path.read_bytes()
        if hashlib.sha256(blob).hexdigest() != sha:
            raise ValueError('fixed source required: ' + name)
        authorities[name] = base.identity(path, blob)
    authorities['kernel_binary'] = base.identity(kernel, kernel.read_bytes())
    authorities['driver'] = base.identity(__file__, Path(__file__).read_bytes())
    result = {'schema': 'homophonic-high-coverage-calibration-v1', 'settings': SETTINGS,
        'authorities': authorities,
        'scope': {'Eye_input_used': False, 'private_fixture_used': False,
            'actual_search_admitted': False, 'unchanged_plaintext_passages': True,
            'full_fit_label_coverage_deliberately_constructed': True,
            'count_balancing_uses_known_fit_plaintext': True,
            'conditional_optimizer_capability_control_not_Eye_generative_inference': True,
            'winners_selected_by_fitting_score_only': True,
            'all_replicates_and_controls_retained': True}, 'cases': []}
    budgets = argparse.Namespace(restarts=12, proposals=200000)
    for ordinal, (language, alphabet, path, sha, size) in enumerate(base.REFERENCES):
        blob = (ROOT / path).read_bytes()
        if len(blob) != size or hashlib.sha256(blob).hexdigest() != sha:
            raise ValueError('unchanged public reference required')
        normalized, deletions = base.normalized(base.pg_body(blob.decode('utf-8')), alphabet)
        weights, plain, unused_frequencies, split = base.model_and_passages(normalized, alphabet)
        true_fit = search.summary_from_text(plain[:6], weights, alphabet)
        true_holdout = search.summary_from_text(plain[6:], weights, alphabet)
        for replicate in range(3):
            for mode_index, mode in enumerate(('copy', 'no_copy')):
                seed = 831006 + 10000 * replicate + 100 * ordinal + 10 * mode_index
                plant = plants.plant(plain, alphabet, mode, seed)
                fit_counts, held_counts = validate_plant(plant, plain, alphabet, mode)
                null, attempts = base.shuffled(plant['ciphertext'], seed + 1000000)
                for control, bodies in (('planted', plant['ciphertext']), ('matched_shuffle', null)):
                    found = search.run_search(kernel, alphabet, weights, bodies, budgets, seed + 2000000)
                    recovery = search.assess(bodies, plain, plant['true_key'], plant['true_opcode'], found, alphabet) if control == 'planted' else None
                    diagnosis = diagnose(found, true_fit, recovery, mode) if recovery else None
                    result['cases'].append({'language': language, 'replicate': replicate, 'mode': mode,
                        'control': control, 'plant_seed': seed, 'shuffle_seed': seed + 1000000,
                        'search_seed': seed + 2000000, 'reference': base.identity(path, blob),
                        'alphabet': alphabet, 'split': split, 'deleted_codepoints': deletions,
                        'plaintext': plain, 'ciphertext': bodies, 'true_key': plant['true_key'],
                        'true_opcode': plant['true_opcode'], 'pool_sizes': plant['pool_sizes'],
                        'generator_metadata': plant['generator_metadata'],
                        'planted_fit_count_summary': fit_counts, 'planted_holdout_count_summary': held_counts,
                        'known_plaintext_fit_summary': true_fit, 'known_plaintext_holdout_summary': true_holdout,
                        'planted_opcode_fit_admissible_on_this_cipher': all(not row or row[0] != plant['true_opcode'] for row in bodies[:6]),
                        'planted_opcode_holdout_admissible_on_this_cipher': all(not row or row[0] != plant['true_opcode'] for row in bodies[6:]),
                        'native': found, 'recovery': recovery, 'diagnosis': diagnosis,
                        'shuffle_attempts': attempts if control == 'matched_shuffle' else None})
                    print(json.dumps({'event': 'case_complete', 'language': language, 'replicate': replicate,
                        'mode': mode, 'control': control, 'holdout_valid': found['holdout_valid'],
                        'holdout_character_accuracy': recovery['holdout_character_accuracy'] if recovery else None,
                        'diagnosis': diagnosis['status'] if diagnosis else None}), flush=True)
    positives = [c for c in result['cases'] if c['control'] == 'planted']
    passed = sum(c['diagnosis']['recovery_threshold_met'] for c in positives)
    result['positive_cases'] = len(positives)
    result['positive_cases_passing'] = passed
    result['status'] = 'RECOVERY_THRESHOLD_MET' if passed == len(positives) else 'RECOVERY_THRESHOLD_NOT_MET'
    if len(result['cases']) != 24 or len(positives) != 12:
        raise ValueError('all fixed24 search cases required')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2); stream.write('\n')
    print(json.dumps({'status': result['status'], 'positive_cases_passing': passed,
        'result': base.identity(args.output, args.output.read_bytes())}, sort_keys=True))


if __name__ == '__main__':
    main()
