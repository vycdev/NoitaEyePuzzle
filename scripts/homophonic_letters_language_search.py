"""Fixed letters-only known-answer calibration of the optional-COPY search.

The same public corpora are normalized without word separators before splitting
or counting quadgrams. This is a conditional capability control, not a language
likelihood or an Eye decoding. Existing search and planting modules are unchanged.
"""
import argparse
import hashlib
import json
from pathlib import Path

import homophonic_language_search as base
import homophonic_copy_language_search as search
import homophonic_coverage_plant as plants
import homophonic_coverage_calibration as coverage

ROOT = Path(__file__).resolve().parents[1]
BASE_SHA = 'b1b0709a5581b4e75328901dda32ce861294ddc46714132fbf313ff0ad7ac1d4'
COPY_SHA = '512252f649ad8206f8640f9c6cd16a9890afcd2188d29f7db623439c612206ae'
KERNEL_SHA = '1637210d9e0d71af56a60a224c72eddd58d5ab477b399335f75d5dcad074fc42'
PLANT_SHA = 'cb610d5ceeeb14798abaaf01d4fe3a3004a2274333f55a68a517d4111c2c2f75'
COVERAGE_SHA = 'f2c11aaa7af39a848d18868c53f3d553a4d722e9dcf9df465ddf8ce0a1559555'
POLICY = 'NFC_UPPERCASE_ALLOWED_ALPHABET_THEN_REMOVE_ASCII_SPACE_BEFORE_SPLIT'
SETTINGS = {**search.SETTINGS, 'restarts': 12, 'proposals': 200000,
    'replicates': 3, 'base_plant_seed': 841006,
    'plant_seed_formula': '841006 + 10000*replicate + 100*language_ordinal + 10*mode_index',
    'shuffle_seed_offset': 1000000, 'search_seed_offset': 2000000,
    'normalization_policy': POLICY}


def letters_normalized(text, original_alphabet):
    """Return letter stream, inherited deletion counts and normalization metadata."""
    if not original_alphabet.endswith(' ') or original_alphabet.count(' ') != 1:
        raise ValueError('original space-bearing alphabet required')
    alphabet = original_alphabet[:-1]
    spaced, deletions = base.normalized(text, original_alphabet)
    letters = spaced.replace(' ', '')
    if not letters or any(char not in alphabet for char in letters):
        raise ValueError('nonempty stream in the letters-only alphabet required')
    return letters, deletions, {
        'policy': POLICY, 'original_alphabet': original_alphabet,
        'alphabet': alphabet, 'alphabet_size': len(alphabet),
        'normalized_with_spaces_codepoints': len(spaced),
        'removed_normalized_ASCII_spaces': spaced.count(' '),
        'letters_codepoints': len(letters), 'spaces_removed_before_split': True,
        'quadgrams_can_cross_former_word_boundaries': True,
    }


def normalization_checks():
    fixtures = (
        ('A a\tB!\nC', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'AABC', 3, {'!': 1}),
        ('\u00c4 a\u0308 \u00f6\n\u00c5!', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
         '\u00c4\u00c4\u00d6\u00c5', 3, {'!': 1}),
        ('THAT TREE', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'THATTREE', 1, {}),
    )
    for text, alphabet, expected, removed, expected_deletions in fixtures:
        letters, deletions, metadata = letters_normalized(text, alphabet)
        if (letters != expected or deletions != expected_deletions or
            metadata['removed_normalized_ASCII_spaces'] != removed):
            raise ValueError('fixed literal letters-only normalization check failed')
    return {'status': 'LITERAL_NORMALIZATION_CHECKS_PASSED', 'checks': len(fixtures)}


def reference_model(reference):
    """Shared calibration/actual policy: verify bytes, strip spaces, then split."""
    if reference not in base.REFERENCES:
        raise ValueError('one of the two pinned public references required')
    language, original_alphabet, path, sha, size = reference
    blob = (ROOT / path).read_bytes()
    if len(blob) != size or hashlib.sha256(blob).hexdigest() != sha:
        raise ValueError('unchanged public reference required')
    text, deletions, normalization = letters_normalized(
        base.pg_body(blob.decode('utf-8')), original_alphabet)
    alphabet = original_alphabet[:-1]
    if len(alphabet) not in (26, 29):
        raise ValueError('fixed English26 or Finnish29 letters-only alphabet required')
    weights, plain, unused_frequencies, split = base.model_and_passages(text, alphabet)
    if len(weights) != len(alphabet) ** 4 or any(' ' in body for body in plain):
        raise ValueError('letters-only passages and dense quad table required')
    return {'language': language, 'alphabet': alphabet,
        'reference': base.identity(path, blob), 'weights': weights, 'plain': plain,
        'split': split, 'deletions': deletions, 'normalization': normalization}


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
        ('coverage_module', Path(coverage.__file__), COVERAGE_SHA),
        ('kernel_source', ROOT / 'scripts/homophonic_copy_anneal.cpp', KERNEL_SHA)):
        blob = path.read_bytes()
        if hashlib.sha256(blob).hexdigest() != sha:
            raise ValueError('fixed source required: ' + name)
        authorities[name] = base.identity(path, blob)
    authorities['kernel_binary'] = base.identity(kernel, kernel.read_bytes())
    authorities['driver'] = base.identity(__file__, Path(__file__).read_bytes())
    result = {'schema': 'homophonic-letters-only-calibration-v1', 'settings': SETTINGS,
        'normalization_checks': normalization_checks(), 'authorities': authorities,
        'scope': {'Eye_input_used': False, 'private_fixture_used': False,
            'actual_search_admitted': False, 'word_separator_is_a_plaintext_symbol': False,
            'normalization_fixed_before_source_split_and_model_training': True,
            'full_fit_label_coverage_deliberately_constructed': True,
            'count_balancing_uses_known_fit_plaintext': True,
            'conditional_optimizer_capability_control_not_Eye_generative_inference': True,
            'winners_selected_by_fitting_score_only': True,
            'all_replicates_and_controls_retained': True,
            'cross_language_or_normalization_raw_score_comparison_valid': False}, 'cases': []}
    budgets = argparse.Namespace(restarts=12, proposals=200000)
    for ordinal, reference in enumerate(base.REFERENCES):
        model = reference_model(reference)
        language, alphabet = model['language'], model['alphabet']
        weights, plain = model['weights'], model['plain']
        true_fit = search.summary_from_text(plain[:6], weights, alphabet)
        true_holdout = search.summary_from_text(plain[6:], weights, alphabet)
        for replicate in range(3):
            for mode_index, mode in enumerate(('copy', 'no_copy')):
                seed = 841006 + 10000 * replicate + 100 * ordinal + 10 * mode_index
                plant = plants.plant(plain, alphabet, mode, seed)
                fit_counts, held_counts = coverage.validate_plant(plant, plain, alphabet, mode)
                null, attempts = base.shuffled(plant['ciphertext'], seed + 1000000)
                for control, bodies in (('planted', plant['ciphertext']), ('matched_shuffle', null)):
                    found = search.run_search(kernel, alphabet, weights, bodies, budgets, seed + 2000000)
                    recovery = search.assess(bodies, plain, plant['true_key'], plant['true_opcode'], found, alphabet) if control == 'planted' else None
                    diagnosis = coverage.diagnose(found, true_fit, recovery, mode) if recovery else None
                    result['cases'].append({'language': language, 'replicate': replicate, 'mode': mode,
                        'control': control, 'plant_seed': seed, 'shuffle_seed': seed + 1000000,
                        'search_seed': seed + 2000000, 'reference': model['reference'],
                        'alphabet': alphabet, 'split': model['split'], 'deleted_codepoints': model['deletions'],
                        'normalization': model['normalization'],
                        'plaintext': plain, 'ciphertext': bodies, 'true_key': plant['true_key'],
                        'true_opcode': plant['true_opcode'], 'pool_sizes': plant['pool_sizes'],
                        'generator_metadata': plant['generator_metadata'],
                        'planted_fit_count_summary': fit_counts, 'planted_holdout_count_summary': held_counts,
                        'searched_fit_count_summary': coverage.count_summary(bodies[:6], plant['true_opcode']),
                        'searched_holdout_count_summary': coverage.count_summary(bodies[6:], plant['true_opcode']),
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
