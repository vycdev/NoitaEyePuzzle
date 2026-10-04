"""First-eight letters-only shared-map/optional-COPY heuristic search.

Six bodies fit the opcode/map; the final two validate the frozen fit winner.
The reference model is the exact calibrated letters-only policy. Invalid COPY
validation is retained without refitting, changing restarts, or inventing a seed.
"""
import argparse
import hashlib
import json
from pathlib import Path

import homophonic_letters_language_search as letters
import homophonic_copy_language_search as search
import homophonic_language_search as base
import first_eight_reader as reader

ROOT = Path(__file__).resolve().parents[1]
LETTERS_SHA = 'b08cca7476a58ac7cbaef46b1bb3a14e0e49a89e9cf53211fa5cdd6eb7ecc8e8'
COPY_SHA = '512252f649ad8206f8640f9c6cd16a9890afcd2188d29f7db623439c612206ae'
BASE_SHA = 'b1b0709a5581b4e75328901dda32ce861294ddc46714132fbf313ff0ad7ac1d4'
COVERAGE_SHA = 'f2c11aaa7af39a848d18868c53f3d553a4d722e9dcf9df465ddf8ce0a1559555'
PLANT_SHA = 'cb610d5ceeeb14798abaaf01d4fe3a3004a2274333f55a68a517d4111c2c2f75'
READER_SHA = '26e2fa0604f3888344a88c4b2fe9088459559e9fed321a94efcf927dcd0cc3f6'
KERNEL_SHA = '1637210d9e0d71af56a60a224c72eddd58d5ab477b399335f75d5dcad074fc42'


def save(path, value):
    blob = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(blob)
    return base.identity(path, blob)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kernel', type=Path, required=True)
    parser.add_argument('--calibration', type=Path,
                        default=ROOT / 'results/homophonic_letters_calibration_v1.json')
    parser.add_argument('--started', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    kernel, started, output = args.kernel.resolve(), args.started.resolve(), args.output.resolve()
    if started == output or started.exists() or output.exists():
        parser.error('distinct fresh marker and result paths required')
    authorities = {}
    for name, path, expected in (
        ('letters_module', Path(letters.__file__), LETTERS_SHA),
        ('base_module', Path(base.__file__), BASE_SHA),
        ('copy_module', Path(search.__file__), COPY_SHA),
        ('coverage_module', Path(letters.coverage.__file__), COVERAGE_SHA),
        ('plant_module', Path(letters.plants.__file__), PLANT_SHA),
        ('reader', Path(reader.__file__), READER_SHA),
        ('kernel_source', ROOT / 'scripts/homophonic_copy_anneal.cpp', KERNEL_SHA)):
        blob = path.read_bytes()
        if hashlib.sha256(blob).hexdigest() != expected:
            raise ValueError('fixed source required: ' + name)
        authorities[name] = base.identity(path, blob)
    calibration_blob = args.calibration.read_bytes()
    calibration = json.loads(calibration_blob)
    if (calibration['schema'] != 'homophonic-letters-only-calibration-v1' or
            calibration['authorities']['driver']['sha256'] != LETTERS_SHA or
            calibration['settings'] != letters.SETTINGS or
            calibration['status'] != 'RECOVERY_THRESHOLD_MET' or
            calibration['positive_cases'] != 12 or calibration['positive_cases_passing'] != 12 or
            len(calibration['cases']) != 24):
        raise ValueError('successful fixed letters-only calibration required')
    for name, expected in (('base_module', BASE_SHA), ('copy_module', COPY_SHA),
                           ('coverage_module', COVERAGE_SHA), ('plant_module', PLANT_SHA),
                           ('kernel_source', KERNEL_SHA)):
        if calibration['authorities'][name]['sha256'] != expected:
            raise ValueError('calibration dependency differs: ' + name)
    positives = [case for case in calibration['cases'] if case['control'] == 'planted']
    if len(positives) != 12 or any(case['diagnosis']['recovery_threshold_met'] is not True for case in positives):
        raise ValueError('all twelve known-answer recovery controls must have passed')
    authorities['calibration'] = base.identity(args.calibration, calibration_blob)
    binary = kernel.read_bytes()
    if hashlib.sha256(binary).hexdigest() != calibration['authorities']['kernel_binary']['sha256']:
        raise ValueError('same calibrated optional-COPY kernel binary required')
    authorities['kernel_binary'] = base.identity(kernel, binary)
    authorities['driver'] = base.identity(__file__, Path(__file__).read_bytes())
    settings = argparse.Namespace(restarts=12, proposals=200000, seed=2841006)
    specification = {'fit_message_indices': list(range(6)), 'holdout_message_indices': [6, 7],
        'directions': ['forward', 'reverse'], 'languages': ['English', 'Finnish'],
        'plaintext_alphabet_sizes': {'English': 26, 'Finnish': 29},
        'normalization_policy': letters.POLICY,
        'restarts': 12, 'proposals_per_restart': 200000, 'seed': 2841006,
        'shuffle_seed': 1841006, 'shuffle_generated_once_then_reversed_with_real_bodies': True,
        'temperature_start': 20, 'temperature_end': 0.05,
        'swap_probability': 0.2, 'opcode_move_probability': 0.02,
        'same_letters_only_reference_model_function_as_calibration': True,
        'one_global_optional_copy_opcode_and_one_shared_map': True,
        'opcode_initialization': 'uniform_fit_admissible_choices_including_none',
        'opcode_at_body_first_forbidden_without_external_seed': True,
        'invalid_holdout_not_refitted_or_used_to_select_another_winner': True,
        'heuristic_scores_not_cross_language_or_normalization_probabilities': True,
        'initial_markers_omitted': True, 'actual_ninth_numeric_decode': False,
        'fit_only_winner_selection': True}
    marker = save(started, {'schema': 'homophonic-letters-language-eye-start-v1',
        'authorities': authorities, 'specification': specification, 'raw_read_follows_marker': True})
    raw = (ROOT / reader.RAW).read_bytes()
    selected = reader.first_eight_edge_input(raw)
    names = [name for name, body in selected['body_rows']]
    bodies = [list(body) for name, body in selected['body_rows']]
    null, attempts = base.shuffled(bodies, 1841006)
    cases = []
    for ordinal, reference in enumerate(base.REFERENCES):
        model = letters.reference_model(reference)
        language, alphabet, weights = model['language'], model['alphabet'], model['weights']
        if len(alphabet) != specification['plaintext_alphabet_sizes'][language]:
            raise ValueError('fixed calibrated letters-only alphabet required')
        for direction in ('forward', 'reverse'):
            for control, source in (('eye', bodies), ('count_preserving_no_repeat_shuffle', null)):
                cipher = source if direction == 'forward' else [list(reversed(row)) for row in source]
                fit = search.run_search(kernel, alphabet, weights, cipher, settings, settings.seed + ordinal)
                decoded_fit = search.decode(cipher[:6], fit['map'], fit['opcode'], alphabet)
                decoded_holdout = search.decode(cipher[6:], fit['map'], fit['opcode'], alphabet)
                if decoded_fit is None or (decoded_holdout is not None) != fit['holdout_valid']:
                    raise ValueError('independent COPY validity differs from fitting-only winner')
                seen = set(c for row in cipher[:6] for c in row)
                held = set(c for row in cipher[6:] for c in row)
                effective_fit = search.collapse(cipher[:6], fit['opcode'])
                effective_holdout = search.collapse(cipher[6:], fit['opcode'])
                effective_seen = set(c for row in effective_fit for c in row)
                effective_held = None if effective_holdout is None else set(c for row in effective_holdout for c in row)
                holdout_per_quad = fit['holdout_score'] / fit['holdout_windows'] if fit['holdout_valid'] else None
                cases.append({'language': language, 'direction': direction, 'control': control,
                    'alphabet': alphabet, 'reference': model['reference'], 'split': model['split'],
                    'normalization': model['normalization'],
                    'deleted_out_of_alphabet_codepoints': model['deletions'], 'native': fit,
                    'fit_distinct_labels': len(seen), 'holdout_distinct_labels': len(held),
                    'holdout_only_labels': sorted(held - seen),
                    'holdout_unseen_label_positions': sum(c not in seen for row in cipher[6:] for c in row),
                    'fit_effective_distinct_labels': len(effective_seen),
                    'holdout_effective_distinct_labels': None if effective_held is None else len(effective_held),
                    'effective_holdout_only_labels': None if effective_held is None else sorted(effective_held - effective_seen),
                    'effective_holdout_unseen_label_positions': None if effective_holdout is None else
                        sum(c not in effective_seen for row in effective_holdout for c in row),
                    'fit_score_per_quad': fit['train_score'] / fit['train_windows'],
                    'holdout_score_per_quad': holdout_per_quad,
                    'decoded_fit': decoded_fit, 'decoded_holdout': decoded_holdout})
                print(json.dumps({'event': 'case_complete', 'language': language,
                    'direction': direction, 'control': control, 'opcode': fit['opcode'],
                    'holdout_valid': fit['holdout_valid'],
                    'fit_score_per_quad': fit['train_score'] / fit['train_windows'],
                    'holdout_score_per_quad': holdout_per_quad}, sort_keys=True), flush=True)
    if len(cases) != 8:
        raise ValueError('exactly eight fixed paired search cases required')
    result = save(output, {'schema': 'homophonic-letters-language-eye-result-v1',
        'status': 'COMPLETED_HEURISTIC_SCREEN',
        'interpretation': 'INCONCLUSIVE_WITHOUT_INDEPENDENT_PLAINTEXT_VALIDATION',
        'authorities': authorities, 'started': marker, 'specification': specification,
        'input': base.identity(reader.RAW, raw), 'input_receipt': selected['input_receipt'],
        'body_names': names, 'body_lengths': list(map(len, bodies)), 'bodies': bodies,
        'shuffle_attempts': attempts, 'null_bodies': null, 'cases': cases,
        'verified_plaintext': False, 'language_or_cipher_family_excluded': False,
        'all_nine_Eye_messages_solved': False})
    print(json.dumps({'status': 'COMPLETED_HEURISTIC_SCREEN', 'result': result}, sort_keys=True))


if __name__ == '__main__':
    main()
